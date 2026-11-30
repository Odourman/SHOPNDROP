package main

type agent struct {
	policy   string
	target   int
	stage    int
	lastPay  int
	restart  int
	seenOver bool
}

var itemPositions = [...]int{20, 42, 58, 74, 90, 106, 122, 138}

func abs(n int) int {
	if n < 0 {
		return -n
	}
	return n
}

// Route to a shelf across an open corridor when changing aisles.
// This agent observes RAM but changes the game only through controller inputs.
func (a *agent) next(c *core, frame int) int {
	mode, x, y, load := c.read(0x80), c.read(0x82), c.read(0x83), c.read(0x85)
	if mode == 0 {
		if frame%30 == 0 {
			return fire
		}
		return neutral
	}
	if mode == 2 {
		if a.restart == 0 {
			a.restart = frame + 155
			a.seenOver = true
		}
		if frame >= a.restart {
			return fire
		}
		return neutral
	}
	a.restart = 0
	if a.policy == "capture" && frame > 14550 && !a.seenOver {
		return neutral
	}
	row := y / 20
	threshold := 4
	if a.policy != "aggressive" && a.lastPay%4 == 0 {
		threshold = 1
	}
	if a.policy == "capture" && a.lastPay >= 3 && a.stage == 0 && load > 0 {
		a.stage = 1
	}
	if a.policy == "collision" && load > 0 || a.stage == 1 {
		if c.read(0x90) == 4 && c.read(0x91) > 0 {
			a.stage = 2
			a.target = -1
			return neutral
		}
		return steer(x, y, c.read(0x98+uint16(row)), row*20+15)
	}
	if load >= threshold || load > 0 && c.read(0x8b) < 5 {
		a.target = -1
		if x < 28 && y < 12 && row == 0 {
			if c.last == fire {
				return neutral
			}
			a.lastPay++
			return fire
		}
		return route(x, y, 18, 8)
	}
	if a.target >= 0 && c.read(0xa4+uint16(a.target)) > 0 {
		a.target = -1
	}
	if a.target < 0 {
		cost := 999
		for lane := 0; lane < 4; lane++ {
			if c.read(0xa4+uint16(lane)) > 0 {
				continue
			}
			tx := itemPositions[c.read(0xa0+uint16(lane))&7] - 3
			ty := lane*20 + 9
			d := routeCost(x, y, tx, ty)
			if a.policy == "aggressive" {
				d -= lane * 9
			}
			if d < cost {
				a.target = lane
				cost = d
			}
		}
	}
	if a.target < 0 {
		return neutral
	}
	tx := itemPositions[c.read(0xa0+uint16(a.target))&7] - 3
	return route(x, y, tx, a.target*20+9)
}

func routeCost(x, y, tx, ty int) int {
	if y/20 != ty/20 {
		return 2*abs(y-ty) + min(abs(x-26)+abs(tx-26), abs(x-124)+abs(tx-124))
	}
	return 2*abs(y-ty) + abs(x-tx)
}

func route(x, y, tx, ty int) int {
	// If we are in the first few rows of the desired aisle, escape the shelf lip first.
	if y/20 == ty/20 && y%20 < 6 && x != tx && (tx >= 32 && tx < 117 || x >= 32 && x < 117) {
		return down
	}
	if y/20 == ty/20 && y%20 < 6 && ty%20 >= 6 {
		return down
	}
	if y/20 == ty/20 {
		return steer(x, y, tx, ty)
	}
	corridor := 26
	if abs(x-124)+abs(tx-124) < abs(x-26)+abs(tx-26) {
		corridor = 124
	}
	if x != corridor {
		return steer(x, y, corridor, y)
	}
	return steer(x, y, corridor, ty)
}

func steer(x, y, tx, ty int) int {
	switch {
	case x < tx:
		return right
	case x > tx:
		return left
	case y < ty:
		return down
	case y > ty:
		return up
	default:
		return neutral
	}
}
