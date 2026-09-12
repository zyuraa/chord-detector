import 'dart:async';
import 'package:web_socket_channel/web_socket_channel.dart';

enum WebSocketStatus {
  disconnected,
  connecting,
  connected,
  error,
}

class WebSocketService {
  WebSocketChannel? _channel;

  WebSocketStatus _currentStatus = WebSocketStatus.disconnected;

  final StreamController<WebSocketStatus> _statusController =
      StreamController<WebSocketStatus>.broadcast();

  /// Stream that the UI can listen to.
  Stream<WebSocketStatus> get status => _statusController.stream;

  /// Current status for synchronous checks.
  WebSocketStatus get currentStatus => _currentStatus;

  void _setStatus(WebSocketStatus status) {
    _currentStatus = status;
    _statusController.add(status);
  }

  Future<void> connect() async {
    // Don't try to establish another connection if we're already connected.
    if (_currentStatus == WebSocketStatus.connected) {
      return;
    }

    _setStatus(WebSocketStatus.connecting);

    try {
      final channel = WebSocketChannel.connect(
        Uri.parse('ws://localhost:8000'),
      );

      _channel = channel;

      // Wait until the WebSocket handshake has completed.
      await channel.ready;

      _setStatus(WebSocketStatus.connected);

      // Listen for incoming messages / connection closure.
      channel.stream.listen(
        (message) {
          print('Received: $message');
        },
        onDone: () {
          _channel = null;
          _setStatus(WebSocketStatus.disconnected);
        },
        onError: (error) {
          _channel = null;
          _setStatus(WebSocketStatus.error);
        },
      );
    } catch (e) {
      _channel = null;
      _setStatus(WebSocketStatus.error);
    }
  }

  void send(dynamic message) {
    if (_currentStatus != WebSocketStatus.connected) {
      return;
    }

    _channel?.sink.add(message);
  }

  Future<void> disconnect() async {
    if (_channel == null) {
      _setStatus(WebSocketStatus.disconnected);
      return;
    }

    await _channel!.sink.close();

    _channel = null;
    _setStatus(WebSocketStatus.disconnected);
  }

  Future<void> dispose() async {
    await _channel?.sink.close();
    _channel = null;

    await _statusController.close();
  }
}