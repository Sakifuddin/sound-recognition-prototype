import sounddevice as sd

# List all audio devices so you can find your mic's name/index
print(sd.query_devices())