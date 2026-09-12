import socket from "./socket";

class AudioManager {
  private stream: MediaStream | null = null;
  private audioContext: AudioContext | null = null;
  private processor: ScriptProcessorNode | null = null;

  async startMic() {
    try {
      // ask for microphone
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });
      console.log("audio enabled");
      // create audio context
      this.audioContext = new AudioContext({
        sampleRate: 44100,
      });

      // deprecated, update later
      const source = this.audioContext.createMediaStreamSource(this.stream);

      // processor node
      this.processor = this.audioContext.createScriptProcessor(4096, 1, 1);

      source.connect(this.processor);
      this.processor.connect(this.audioContext.destination);

      this.processor.onaudioprocess = (event) => {
        const input = event.inputBuffer.getChannelData(0);

        // float32array datatype
        if (socket.readyState === WebSocket.OPEN) {
          socket.send(input.buffer);
        }
      };

    } catch(err) {
      console.error("Mic access denied", err);
    }
  }

  toggleMic(muted: boolean) {
    if (!this.stream) return;

    this.stream.getTracks().forEach(track => {
      track.enabled = muted;
    });

    console.log(muted ? "Muted" : "Unmuted");
  }
}

const audioManager = new AudioManager();

export default audioManager;