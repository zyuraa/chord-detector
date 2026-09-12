class AudioProcessor extends AudioWorkletProcessor {
  process(inputs, outputs, parameters) {
    const input = inputs[0];

    if (input.length > 0) {
      const channelData = input[0];

      // copy buffer
      const audioData = new Float32Array(channelData);

      // send to main thread
      this.port.postMessage(audioData);
    }

    return true;
  }
}

registerProcessor("audio-processor", AudioProcessor);