const socket = new WebSocket("ws://localhost:8000/ws");

socket.onopen = () => {
  console.log("WebSocket connected");
};

socket.onclose = () => {
  console.log("WebSocket disconnected");
};

socket.onerror = (err) => {
  console.error(err);
};

export default socket;