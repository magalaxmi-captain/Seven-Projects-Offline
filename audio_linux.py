import ctypes as c

def record():
    # PulseAudio simple API, also supported by PipeWire's Pulse server.
    class Spec(c.Structure):
        _fields_ = [('format',c.c_int),('rate',c.c_uint32),('channels',c.c_uint8)]
    lib=c.CDLL('libpulse-simple.so.0')
    lib.pa_simple_new.restype=c.c_void_p
    spec=Spec(3,16000,1)
    stream=lib.pa_simple_new(None,b'Seven',2,None,b'Jarvis',c.byref(spec),None,None,None)
    if not stream: raise RuntimeError('Check default microphone in Sound settings')
    data=c.create_string_buffer(96000)
    try:
        if lib.pa_simple_read(c.c_void_p(stream),data,c.c_size_t(len(data)),None)<0:
            raise RuntimeError('Recording failed')
        return data.raw
    finally:
        lib.pa_simple_free(c.c_void_p(stream))
