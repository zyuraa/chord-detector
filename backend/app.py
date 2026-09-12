from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from audio_processor import AudioProcessor

app = FastAPI()

origins = [
    "http://localhost",
    "http://localhost:56198",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    audio_processor = AudioProcessor()

    while True:
        # receive raw audio bytes
        data = await websocket.receive_bytes()



        # convert bytes to float32 numpy array
        audio_int16 = np.frombuffer(data, dtype=np.int16)
        audio_float32 = audio_int16.astype(np.float32)

        print(audio_float32[:10])

        audio_processor.update_buffer(audio_float32)

        chroma = audio_processor.get_chroma()

        print(chroma)
        # send result back
        await websocket.send_json({
            "message": "received",
            #"chord": chroma
        })