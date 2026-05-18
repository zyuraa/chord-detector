from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

app = FastAPI()

origins = [
    "http://localhost",
    "http://localhost:5173",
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

    while True:
        # receive raw audio bytes
        data = await websocket.receive_bytes()



        # convert bytes → float32 numpy array
        audio = np.frombuffer(data, dtype=np.float32)

        print(audio[:10])

        # your processing here
        # chord = detect_chord(audio)

        # send result back
        await websocket.send_json({
            "message": "received",
            # "chord": chord
        })