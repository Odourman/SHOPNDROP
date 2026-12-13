"""Local copy of the reference libretro callback contract (Stella class only)."""
import ctypes as C
from pathlib import Path
from PIL import Image
NEUTRAL, UP, DOWN, LEFT, RIGHT, FIRE, RESET = range(7)
BUTTON = {UP: 4, DOWN: 5, LEFT: 6, RIGHT: 7, FIRE: 0, RESET: 3}
ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
SAMPLE = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
POLL = C.CFUNCTYPE(None)
INPUT = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
class Info(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p),("size", C.c_size_t), ("meta", C.c_char_p)]
class Geometry(C.Structure):
    _fields_ = [(name,C.c_uint) for name in ("width","height","max_width","max_height")]+[("aspect",C.c_float)]
class Timing(C.Structure):
    _fields_=[("fps",C.c_double),("rate",C.c_double)]
class AV(C.Structure):
    _fields_=[("geometry",Geometry),("timing",Timing)]
class Stella:
    def __init__(self,path,rom,record):
        self.core=C.CDLL(str(Path(path).resolve()));self.mask=0;self.record=record;self.image=None;self.pipe=None;self.sound=None;self.audio_samples=0;self.video_frames=0
        self.callbacks={"environment":ENV(self.environment),"video_refresh":VIDEO(self.video),"audio_sample_batch":AUDIO(self.audio),"audio_sample":SAMPLE(lambda *_:None),"input_poll":POLL(lambda:None),"input_state":INPUT(self.controller)}
        for name,cb in self.callbacks.items():getattr(self.core,f"retro_set_{name}")(cb)
        self.core.retro_init();blob=Path(rom).read_bytes();self.buffer=C.create_string_buffer(blob);info=Info(str(rom).encode(),C.cast(self.buffer,C.c_void_p),len(blob),None)
        self.core.retro_load_game.argtypes=[C.POINTER(Info)];self.core.retro_load_game.restype=C.c_bool
        if not self.core.retro_load_game(C.byref(info)):raise RuntimeError('Stella could not load game')
        self.core.retro_get_system_av_info(C.byref(av:=AV()));self.fps,self.rate=av.timing.fps,av.timing.rate
        self.core.retro_get_memory_data.restype=C.POINTER(C.c_uint8*128);self.core.retro_get_memory_size.restype=C.c_size_t
        assert self.core.retro_get_memory_size(2)==128;self.ram=self.core.retro_get_memory_data(2).contents
    def environment(self,cmd,arg):
        if cmd==10:return C.cast(arg,C.POINTER(C.c_int))[0]==1
        if cmd==17:C.cast(arg,C.POINTER(C.c_bool))[0]=False;return True
        if cmd in (51,65587):return True
        return False
    def controller(self,port,device,_index,key):
        if port or device!=1:return 0
        return self.mask if key==256 else bool(self.mask & (1<<key))
    def video(self,data,width,height,pitch):
        if not data:return
        self.video_frames+=1
        if not self.record:return
        pixels=C.string_at(data,pitch*height);self.image=Image.frombytes('RGB',(width,height),pixels,'raw','BGRX',pitch)
        if self.pipe:
            frame=self.image
            if frame.size!=(self.width,self.height):
                canvas=Image.new('RGB',(self.width,self.height));canvas.paste(frame,(0,0));frame=canvas
            self.pipe.stdin.write(frame.tobytes())
    def audio(self,data,count):
        self.audio_samples+=count
        if self.sound:self.sound.write(C.string_at(data,count*4))
        return count
    def step(self,action):
        self.mask=0 if action==NEUTRAL else 1<<BUTTON[action];self.core.retro_run()
    def close(self):
        self.core.retro_unload_game();self.core.retro_deinit()
