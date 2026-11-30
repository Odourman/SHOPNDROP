"""Run the Stella libretro core with deterministic Atari controller inputs."""

import argparse
import ctypes as C
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

NEUTRAL, UP, DOWN, LEFT, RIGHT, FIRE, RESET = range(7)
BUTTON = {UP: 4, DOWN: 5, LEFT: 6, RIGHT: 7, FIRE: 0, RESET: 3}
SHELVES = (20, 42, 58, 74, 90, 106, 122, 138)
ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
SAMPLE = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
POLL = C.CFUNCTYPE(None)
INPUT = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)


class Info(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p),
                ("size", C.c_size_t), ("meta", C.c_char_p)]


class Geometry(C.Structure):
    _fields_ = [(name, C.c_uint) for name in ("width", "height", "max_width", "max_height")]
    _fields_ += [("aspect", C.c_float)]


class Timing(C.Structure):
    _fields_ = [("fps", C.c_double), ("rate", C.c_double)]


class AV(C.Structure):
    _fields_ = [("geometry", Geometry), ("timing", Timing)]


class Stella:
    def __init__(self, path, rom, record):
        self.core = C.CDLL(str(Path(path).resolve()))
        self.mask = 0
        self.record = record
        self.image = None
        self.pipe = None
        self.sound = None
        self.audio_samples = 0
        self.video_frames = 0
        self.callbacks = {
            "environment": ENV(self.environment),
            "video_refresh": VIDEO(self.video),
            "audio_sample_batch": AUDIO(self.audio),
            "audio_sample": SAMPLE(lambda *_: None),
            "input_poll": POLL(lambda: None),
            "input_state": INPUT(self.controller),
        }
        for name, callback in self.callbacks.items():
            getattr(self.core, f"retro_set_{name}")(callback)
        self.core.retro_init()
        blob = Path(rom).read_bytes()
        self.buffer = C.create_string_buffer(blob)
        info = Info(str(rom).encode(), C.cast(self.buffer, C.c_void_p), len(blob), None)
        self.core.retro_load_game.argtypes = [C.POINTER(Info)]
        self.core.retro_load_game.restype = C.c_bool
        if not self.core.retro_load_game(C.byref(info)):
            raise RuntimeError("Stella could not load the game")
        self.core.retro_get_system_av_info(C.byref(av := AV()))
        self.fps, self.rate = av.timing.fps, av.timing.rate
        self.core.retro_get_memory_data.restype = C.POINTER(C.c_uint8 * 128)
        self.core.retro_get_memory_size.restype = C.c_size_t
        assert self.core.retro_get_memory_size(2) == 128
        self.ram = self.core.retro_get_memory_data(2).contents

    def environment(self, command, argument):
        if command == 10:
            return C.cast(argument, C.POINTER(C.c_int))[0] == 1
        if command in (17,):
            C.cast(argument, C.POINTER(C.c_bool))[0] = False
            return True
        if command in (51, 65587):
            return True
        return False

    def controller(self, port, device, _index, key):
        if port or device != 1:
            return 0
        return self.mask if key == 256 else bool(self.mask & (1 << key))

    def video(self, data, width, height, pitch):
        if not data:
            return
        self.video_frames += 1
        if not self.record:
            return
        # The core reports packed XRGB8888. On this host the byte order is BGRX.
        pixels = C.string_at(data, pitch * height)
        self.image = Image.frombytes("RGB", (width, height), pixels, "raw", "BGRX", pitch)
        if self.pipe:
            frame = self.image
            if frame.size != (self.width, self.height):
                canvas = Image.new("RGB", (self.width, self.height))
                canvas.paste(frame, (0, 0))
                frame = canvas
            self.pipe.stdin.write(frame.tobytes())

    def audio(self, data, count):
        self.audio_samples += count
        if self.sound:
            self.sound.write(C.string_at(data, count * 4))
        return count

    def step(self, action):
        self.mask = 0 if action == NEUTRAL else 1 << BUTTON[action]
        self.core.retro_run()

    def close(self):
        self.core.retro_unload_game()
        self.core.retro_deinit()


def steer(x, y, tx, ty):
    if x != tx:
        return LEFT if x > tx else RIGHT
    if y != ty:
        return UP if y > ty else DOWN
    return NEUTRAL


def route(x, y, tx, ty):
    if y // 20 == ty // 20:
        crossing_shelf = 32 <= tx < 117 or 32 <= x < 117
        if y % 20 < 6 and (ty % 20 >= 6 or x != tx and crossing_shelf):
            return DOWN
        return steer(x, y, tx, ty)
    corridor = min((26, 124), key=lambda col: abs(x - col) + abs(tx - col))
    return steer(x, y, corridor, ty)


def cost(x, y, tx, ty):
    horizontal = abs(x - tx)
    if y // 20 != ty // 20:
        horizontal = min(abs(x - col) + abs(tx - col) for col in (26, 124))
    return horizontal + 2 * abs(y - ty)


class Driver:
    def __init__(self, style, seed, length):
        self.style = style
        self.rng = random.Random(seed)
        self.length = length
        self.target = None
        self.previous_input = NEUTRAL
        self.restart = None
        self.payments = 0
        self.spill_shown = False
        self.stage = 0

    def decide(self, ram, frame):
        mode, _, x, y, _, load = ram[:6]
        if frame < 120:
            return NEUTRAL
        if mode == 0:
            return FIRE if frame % 20 == 0 else NEUTRAL
        if self.style == "random":
            return self.rng.randrange(7) if frame % 9 == 0 else self.previous_input
        if self.style == "rapid":
            return self.rng.randrange(7) if frame % 31 == 0 else 1 + frame % 4
        if mode == 2:
            if self.restart is None:
                self.restart = frame + 155
                self.stage += 1
            if frame >= self.restart:
                self.payments = 0
                self.target = None
                return FIRE
            return NEUTRAL
        self.restart = None
        if self.style == "capture" and self.stage == 0 and frame > self.length - 5300:
            return NEUTRAL
        if ram[16] == 4 and ram[17] > 0 and load == 0:
            self.spill_shown = self.spill_shown or self.payments >= 3
        if ((self.style == "collision" or
             self.style == "capture" and self.payments >= 3 and not self.spill_shown) and load):
            return steer(x, y, ram[24 + y // 20], y // 20 * 20 + 15)
        threshold = 4 if self.style == "aggressive" or self.payments % 4 else 1
        if load >= threshold or load and ram[11] < 5:
            self.target = None
            if x < 28 and y < 12:
                if self.previous_input == FIRE:
                    return NEUTRAL
                self.payments += 1
                return FIRE
            return route(x, y, 18, 8)
        if self.target is not None and ram[36 + self.target]:
            self.target = None
        if self.target is None:
            options = []
            for aisle in range(4):
                if not ram[36 + aisle]:
                    tx = SHELVES[ram[32 + aisle] & 7] - 3
                    weight = -9 * aisle if self.style == "aggressive" else 0
                    options.append((cost(x, y, tx, aisle * 20 + 9) + weight, aisle))
            if not options:
                return NEUTRAL
            self.target = min(options)[1]
        tx = SHELVES[ram[32 + self.target] & 7] - 3
        return route(x, y, tx, self.target * 20 + 9)


def bcd(ram, offset, length):
    value = 0
    for byte in reversed(ram[offset:offset + length]):
        high, low = divmod(byte, 16)
        assert high < 10 and low < 10
        value = value * 100 + high * 10 + low
    return value


def run(args):
    record = bool(args.video or args.images)
    machine = Stella(args.core, args.rom, record)
    drive = Driver(args.profile, args.seed, args.frames)
    result = Counter()
    timeline = []
    kinds = set()
    previous = None
    if args.images:
        Path(args.images).mkdir(parents=True, exist_ok=True)
    tape = bytearray()
    pending_image = None
    for i in range(args.frames):
        if i == 30 and args.video:
            # Stabilise the emulator's overscan detection before locking video geometry.
            machine.width, machine.height = machine.image.size
            machine.pipe = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                 "-s", f"{machine.width}x{machine.height}", "-r", str(machine.fps),
                 "-i", "-", "-vf", "scale=640:480:flags=neighbor", "-c:v", "libx264",
                 "-threads", "2", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                 args.video + ".video.mp4"], stdin=subprocess.PIPE)
            machine.sound = open(args.video + ".pcm", "wb")
        a = drive.decide(machine.ram, i)
        drive.previous_input = a
        if args.replay:
            tape.append(a)
        machine.step(a)
        if i and i % 50000 == 0:
            print(f"{args.profile}: {i} frames, {result['active']} active", file=sys.stderr, flush=True)
        if pending_image and machine.image:
            machine.image.save(Path(args.images) / f"{pending_image}.png")
            pending_image = None
        if i < 10:
            continue
        ram = machine.ram
        mode, _, x, y, _, load = ram[:6]
        assert mode <= 2 and 8 <= x <= 141 and 3 <= y <= 77
        assert load <= 4 and ram[11] <= 75 and 1 <= ram[13] <= 9
        score, cart, best = bcd(ram, 8, 3), bcd(ram, 6, 2), bcd(ram, 18, 3)
        assert score <= best and (load != 0 or cart == 0)
        result["active"] += mode == 1
        result["max_level"] = max(result["max_level"], ram[13])
        result["max_score"] = max(result["max_score"], score)
        if mode == 1:
            result["input_" + str(a)] += 1
        if previous is None:
            kind = "title"
        elif mode == 2 and previous[0] != 2:
            kind = "game_over"
        elif mode == 1 and previous[0] != 1:
            kind = "restart" if previous[0] == 2 else "start"
        elif score > previous[2]:
            kind = "full_checkout" if previous[1] == 4 else "partial_checkout"
        elif load < previous[1] and score == previous[2] and ram[16] == 4:
            kind = "spill"
        elif load > previous[1]:
            kind = "cart_full" if load == 4 else "pickup"
        else:
            kind = None
        if kind:
            result[kind] += 1
            if kind not in kinds or kind in ("full_checkout", "partial_checkout", "spill", "game_over"):
                timeline.append(dict(frame=i, kind=kind, load=load, score=score,
                                     level=ram[13], seconds=ram[11], x=x, y=y))
            if args.images and kind not in kinds and machine.image:
                pending_image = kind
            kinds.add(kind)
        previous = mode, load, score
    if machine.pipe:
        machine.pipe.stdin.close()
        if machine.pipe.wait():
            raise RuntimeError("video encoder failed")
        machine.sound.close()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", args.video + ".video.mp4",
                        "-f", "s16le", "-ar", str(round(machine.rate)), "-ac", "2",
                        "-i", args.video + ".pcm", "-af", "apad", "-shortest", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "112k", "-movflags", "+faststart", args.video], check=True)
    if args.replay:
        Path(args.replay).write_bytes(tape)
    machine.close()
    print(json.dumps(dict(profile=args.profile, seed=args.seed, frames=args.frames,
                          engine="Stella libretro", fps=machine.fps, audio_rate=machine.rate,
                          audio_sample_frames=machine.audio_samples,
                          video_frames=machine.video_frames,
                          counts=dict(result), timeline=timeline), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True)
    parser.add_argument("--rom", default="build/SHOPNDROP_NTSC.bin")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--profile", default="agent",
                        choices=("agent", "random", "rapid", "aggressive", "collision", "capture"))
    parser.add_argument("--seed", type=int, default=47)
    parser.add_argument("--images")
    parser.add_argument("--video")
    parser.add_argument("--replay")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
