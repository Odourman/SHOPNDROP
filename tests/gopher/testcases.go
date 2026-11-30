package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func attachTrace(path string) {
	if path == "" {
		return
	}
	names := map[string]struct {
		bank uint32
		name string
	}{
		"Frame": {2, "frame"}, "HudSection": {2, "hud"},
		"ArenaBand": {2, "band"}, "Footer": {2, "footer"},
		"VisibleGate": {2, "vb_end"}, "OverscanGate": {2, "os_end"}, "VBlankWorkDone": {2, "vb_work"}, "OverscanWorkDone": {2, "os_work"},
	}
	f, err := os.Open(path)
	check(err)
	defer f.Close()
	sc := bufio.NewScanner(f)
	for sc.Scan() {
		parts := strings.Fields(sc.Text())
		if len(parts) < 2 {
			continue
		}
		if item, ok := names[parts[0]]; ok {
			pc, err := strconv.ParseUint(parts[1], 16, 16)
			check(err)
			tracePoints[item.bank<<16|uint32(pc)] = item.name
		}
	}
	check(sc.Err())
}

func require(condition bool, label string) {
	if !condition {
		panic("failed: " + label)
	}
}

func runDirected(rom string) map[string]any {
	c := newCore(rom)
	defer c.End()
	for i := 0; i < 5; i++ {
		c.frame(neutral, false)
	}
	require(c.read(0x80) == 0, "power-on title")
	c.frame(fire, false)
	require(c.read(0x80) == 1, "start")
	for i := 0; i < 14; i++ {
		c.frame(up, false)
	}
	require(c.read(0x85) == 1 && c.read(0x86) == 0x40, "natural first pickup")
	c.frame(fire, false)
	require(c.read(0x85) == 0 && c.read(0x88) == 0x40, "one-item checkout")
	c.frame(right, false)
	require(c.read(0x82) == 19, "right")
	c.frame(left, false)
	require(c.read(0x82) == 18, "left")
	y := c.read(0x83)
	c.frame(down, false)
	c.frame(down, false)
	require(c.read(0x83) == y+1, "down")
	c.frame(up, false)
	c.frame(up, false)
	require(c.read(0x83) == y, "up")
	c.frame(reset, false)
	require(c.read(0x88) == 0 && c.read(0x92) == 0x40, "console restart preserves session record")
	pass := []string{"power-on title", "fire starts game", "natural pickup", "one-item checkout", "four directions", "console reset and session record"}

	// From this point, RAM changes are explicit fixtures applied before running actual ROM instructions.
	c.put(0x82, 70)
	c.put(0x83, 26)
	c.frame(up, false)
	c.frame(up, false)
	require(c.read(0x83) == 26, "shelf blocks motion")
	pass = append(pass, "shelf collision")

	c.put(0x85, 3)
	c.put(0x86, 0x70)
	c.put(0x87, 1)
	c.put(0x82, 90)
	c.put(0x83, 69)
	c.put(0xa3, 28)
	c.put(0xa7, 0)
	c.frame(neutral, false)
	require(c.read(0x85) == 4 && c.read(0x86) == 0x10 && c.read(0x87) == 4, "4th item and BCD carry")
	c.put(0xa7, 0)
	c.put(0xa3, 28)
	c.frame(neutral, false)
	require(c.read(0x85) == 4 && c.read(0x87) == 4, "capacity cap")
	c.put(0x82, 18)
	c.put(0x83, 8)
	c.put(0x8e, 2)
	c.frame(fire, false)
	require(c.read(0x85) == 0 && c.read(0x88) == 0x10 && c.read(0x89) == 4, "full checkout")
	require(c.read(0x8d) == 2 && c.read(0x8b) >= 67, "progress and time bonuses")
	pass = append(pass, "full cart", "capacity cap", "full checkout BCD", "progression and bonuses")

	c.put(0x82, 22)
	c.put(0x83, 11)
	c.put(0x98, 22)
	c.put(0x85, 2)
	c.put(0x86, 0x90)
	c.frame(neutral, false)
	c.put(0x8f, 0)
	c.put(0x85, 2)
	c.put(0x86, 0x90)
	c.frame(fire, false)
	require(c.read(0x85) == 0 && c.read(0x86) == 0 && c.read(0x88) == 0x10, "spill and score retention")
	require(c.read(0x90) == 4, "collision precedes checkout")
	pass = append(pass, "collision drops all unpaid items", "paid score survives", "collision before checkout")

	c.put(0x88, 0x80)
	c.put(0x89, 0x99)
	c.put(0x8a, 0x99)
	c.put(0x85, 1)
	c.put(0x86, 0x45)
	c.frame(neutral, false)
	c.frame(fire, false)
	require(c.read(0x88) == 0x99 && c.read(0x89) == 0x99 && c.read(0x8a) == 0x99, "score saturation")
	c.put(0x8b, 1)
	c.put(0x8c, 1)
	c.frame(neutral, false)
	require(c.read(0x80) == 2, "game over")
	c.frame(fire, false)
	require(c.read(0x80) == 1 && c.read(0x85) == 0 && c.read(0x88) == 0 && c.read(0x92) == 0x99, "restart clean, record retained")
	pass = append(pass, "6-digit score saturation", "game over", "clean replay with record")
	for _, trial := range []struct {
		load, paidLo, paidMid, expectedLo, expectedMid int
	}{
		{2, 0x55, 1, 0x55, 1},
		{3, 0x80, 2, 0x35, 4},
	} {
		c.frame(neutral, false)
		c.put(0x82, 18)
		c.put(0x83, 8)
		c.put(0x85, trial.load)
		c.put(0x86, trial.paidLo)
		c.put(0x87, trial.paidMid)
		c.frame(fire, false)
		require(c.read(0x85) == 0 && c.read(0x88) == trial.expectedLo && c.read(0x89) == trial.expectedMid,
			fmt.Sprintf("checkout with %d items", trial.load))
	}
	pass = append(pass, "two- and three-item checkout arithmetic")

	return map[string]any{"profile": "directed", "first_six_controller_only": true, "remaining_use_state_fixtures": true, "passed": pass, "scanlines": c.Lines, "mapper": fmt.Sprint(c.Mem.Cart.ID())}
}
