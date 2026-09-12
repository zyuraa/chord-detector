import { useState, useEffect } from "react";
import audioManager from "../scripts/audioManager.ts";

export default function MicToggle() {
  const [muted, setMuted] = useState(false);

  useEffect(() => {
    audioManager.startMic();
  }, []);

  const toggle = async () => {
    audioManager.toggleMic(!muted);
    setMuted(!muted);
  };

  return (
    <button className="button" onClick={toggle}>
      {!muted ? "Stop Mic" : "Start Mic"}
    </button>
  );
}