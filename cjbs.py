
from vosk import Model, SetLogLevel
SetLogLevel(0)
print('Loading Russian model...')
m = Model('models/vosk-model-small-ru-0.22')
print('Russian model OK')