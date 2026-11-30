// Execute the assembled cartridge with real joystick events and measure its state.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"math/rand"
	"os"

	"github.com/jetsetilly/gopher2600/cartridgeloader"
	"github.com/jetsetilly/gopher2600/environment"
	"github.com/jetsetilly/gopher2600/hardware"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports"
	"github.com/jetsetilly/gopher2600/hardware/riot/ports/plugging"
	"github.com/jetsetilly/gopher2600/hardware/riot/timer"
	"github.com/jetsetilly/gopher2600/hardware/television"
	"github.com/jetsetilly/gopher2600/hardware/television/frameinfo"
)

const (
	neutral = iota
	up
	down
	left
	right
	fire
	reset
)

var joystick = []ports.Event{ports.Centre, ports.Up, ports.Down, ports.Left, ports.Right}

type counter map[int]int
type raster struct {
	frameinfo.Current
	Lines counter
}

func (r *raster) NewFrame(f frameinfo.Current) error {
	r.Current = f
	if f.FrameNum > 2 {
		r.Lines[f.TotalScanlines]++
	}
	return nil
}

func check(err error) {
	if err != nil {
		panic(err)
	}
}

type core struct {
	*hardware.VCS
	*raster
	last            int
	minSP           int
	banks           counter
	bankTransitions counter
	timing          map[string]counter
	lastBank        int
}

func newCore(rom string) *core {
	tv, err := television.NewTelevision("NTSC")
	check(err)
	tv.SetFPSLimit(false)
	vcs, err := hardware.NewVCS(environment.MainEmulation, tv, nil, nil)
	check(err)
	vcs.Env.Normalise()
	cart, err := cartridgeloader.NewLoaderFromFilename(rom, "AUTO", "AUTO", nil, tv)
	check(err)
	defer cart.Close()
	check(vcs.AttachCartridge(cart, nil))
	r := &raster{Lines: make(counter)}
	tv.AddFrameTrigger(r)
	return &core{VCS: vcs, raster: r, minSP: 255, banks: make(counter), bankTransitions: make(counter), timing: make(map[string]counter), lastBank: -1}
}
func (c *core) read(a uint16) int {
	value, err := c.Mem.Peek(a)
	check(err)
	return int(value)
}
func (c *core) put(a uint16, v int) {
	check(c.Mem.Poke(a, uint8(v)))
}
func (c *core) send(a int) {
	if a == c.last {
		return
	}
	for _, sw := range []struct {
		port  plugging.PortID
		event ports.Event
		key   int
	}{
		{plugging.PortLeft, ports.Fire, fire}, {plugging.PortPanel, ports.PanelReset, reset},
	} {
		if a == sw.key || c.last == sw.key {
			_, err := c.Input.HandleInputEvent(ports.InputEvent{Port: sw.port, Ev: sw.event, D: a == sw.key})
			check(err)
		}
	}
	direction := a
	if direction > right {
		direction = neutral
	}
	var data ports.EventData = ports.DataStickSet
	if direction == neutral {
		data = nil
	}
	_, err := c.Input.HandleInputEvent(ports.InputEvent{Port: plugging.PortLeft, Ev: joystick[direction], D: data})
	check(err)
	c.last = a
}

func (c *core) frame(input int, trace bool) {
	c.send(input)
	if !trace {
		check(c.RunForFrameCount(1, nil))
	} else {
		target := c.TV.GetCoords().Frame + 1
		for c.TV.GetCoords().Frame < target && !c.CPU.Jammed {
			pc := c.CPU.PC.Value()
			bank := c.Mem.Cart.GetBank(pc).Number
			c.banks[bank]++
			if bank != c.lastBank && c.lastBank >= 0 {
				c.bankTransitions[c.lastBank*10+bank]++
			}
			c.lastBank = bank
			c.minSP = min(c.minSP, int(c.CPU.SP.Value()))
			if label, ok := tracePoints[uint32(bank)<<16|uint32(pc)]; ok {
				if c.timing[label] == nil {
					c.timing[label] = make(counter)
				}
				coords := c.TV.GetCoords()
				c.timing[label][coords.Scanline*228+coords.Clock]++
				if label == "vb_work" || label == "os_work" {
					if c.RIOT.Timer.PeekState("divider").(timer.Divider) != timer.TIM64T || c.RIOT.Timer.PeekState("intim").(uint8) == 0 {
						panic("RIOT deadline exhausted at " + label)
					}
				}
				if label == "vb_end" || label == "os_end" {
					if c.RIOT.Timer.PeekState("timint").(uint8)&0x80 != 0 {
						if c.timing["underflow"] == nil {
							c.timing["underflow"] = make(counter)
						}
						c.timing["underflow"][bank]++
					}
				}
			}
			check(c.Step(nil))
		}
	}
	if c.CPU.Jammed || c.CPU.Status.DecimalMode {
		panic(fmt.Sprintf("CPU jam=%v decimal=%v PC=%04x SP=%02x mapper=%s pos=%v lines=%v banks=%v timing=%v", c.CPU.Jammed, c.CPU.Status.DecimalMode, c.CPU.PC.Value(), c.CPU.SP.Value(), c.Mem.Cart.ID(), c.TV.GetCoords(), c.Lines, c.banks, c.timing))
	}
}

var tracePoints = make(map[uint32]string)

func main() {
	rom := flag.String("rom", "../../build/SHOPNDROP_NTSC.bin", "ROM path")
	frames := flag.Int("frames", 600, "number of frames")
	profile := flag.String("profile", "random", "random, agent, aggressive, collision, capture or directed")
	seed := flag.Int64("seed", 47, "random seed")
	replay := flag.String("replay", "", "write controller bytes")
	trace := flag.Bool("trace", false, "sample instruction boundaries")
	symbol := flag.String("symbols", "", "symbol file for raster probes")
	flag.Parse()
	attachTrace(*symbol)
	if *profile == "directed" {
		report(runDirected(*rom))
		return
	}
	c := newCore(*rom)
	defer c.End()
	random := rand.New(rand.NewSource(*seed))
	events := make(counter)
	states := make(counter)
	active := 0
	high := 0
	var input int
	var tape []byte
	a := agent{policy: *profile, target: -1}
	for i := 0; i < *frames; i++ {
		mode := c.read(0x80)
		if mode == 1 {
			active++
		}
		switch {
		case i < 100:
			input = neutral
		case i == 100:
			input = fire
		case *profile == "random":
			if i%13 == 0 {
				input = random.Intn(7)
			}
		default:
			input = a.next(c, i)
		}
		if *replay != "" {
			tape = append(tape, byte(input))
		}
		c.frame(input, *trace)
		if i >= 8 {
			states[c.read(0x80)]++
			events[c.read(0xf3)]++
			high = max(high, c.read(0x8d))
			assertState(c)
		}
	}
	if *frames > 3 && c.Lines[262] != *frames-3 {
		panic(fmt.Sprintf("nonstandard raster counts: %v", c.Lines))
	}
	if *replay != "" {
		check(os.WriteFile(*replay, tape, 0644))
	}
	report(map[string]any{
		"profile": *profile, "seed": *seed, "frames": *frames, "active": active,
		"events": events, "modes": states, "max_level": high, "scanlines": c.Lines,
		"bank_step_samples": c.banks, "bank_transitions": c.bankTransitions,
		"minimum_sp": c.minSP, "raster_probes": c.timing,
	})
}

func report(data any) {
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	check(enc.Encode(data))
}

func assertState(c *core) {
	if mode := c.read(0x80); mode > 2 {
		panic("mode")
	}
	if x, y := c.read(0x82), c.read(0x83); x < 8 || x > 141 || y < 3 || y > 77 {
		panic(fmt.Sprintf("player bounds: %d,%d mode %d, PC %04x mapper %s, coords %v", x, y, c.read(0x80), c.CPU.PC.Value(), c.Mem.Cart.ID(), c.TV.GetCoords()))
	}
	if c.read(0x85) > 4 || c.read(0x8b) > 75 || c.read(0x8d) > 9 {
		panic("load/time/level bounds")
	}
	for _, address := range []uint16{0x86, 0x87, 0x88, 0x89, 0x8a, 0x92, 0x93, 0x94} {
		v := c.read(address)
		if v>>4 > 9 || v&15 > 9 {
			panic("invalid BCD")
		}
	}
}
