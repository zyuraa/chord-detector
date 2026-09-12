import 'package:flutter/material.dart';
import 'dart:async';
import '../services/web_socket_service.dart';
import 'package:record/record.dart';

import 'dart:typed_data'; // uint

class AudioStreamScreen extends StatefulWidget {
  const AudioStreamScreen({super.key});

  @override
  State<AudioStreamScreen> createState() => _AudioStreamScreenState();
}

class _AudioStreamScreenState extends State<AudioStreamScreen> {
  static const SR = 44100;

  final AudioRecorder _audioRecorder = AudioRecorder();
  StreamSubscription<Uint8List>? _audioStreamSubscription;
  bool _isRecording = false;
  final WebSocketService _webSocketService = WebSocketService();

  @override
  void initState() {
    super.initState();

    _connect();
  }

  Future<void> _connect() async {
    await _webSocketService.connect();
  }

  @override
  void dispose() {
    _webSocketService.dispose();
    super.dispose();
  }

  // async toggle mic on off
  Future<void> _toggleStreaming() async {
    if (_isRecording) {
      await _stopStreaming();
    } else {
      await _startStreaming();
    }
  }

  // async start recording mic
  Future<void> _startStreaming() async {
    final hasPermission = await _audioRecorder.hasPermission();
    if (!hasPermission) return;

    // Start recording stream (16kHz, mono, PCM 16-bit is standard for ML/speech tasks)
    final stream = await _audioRecorder.startStream(
      const RecordConfig(
        encoder: AudioEncoder.pcm16bits,
        sampleRate: SR,
        numChannels: 1,
      ),
    );

    // FFT expects a 32-bit integer around, so that conversion will be done in
    // backend
    _audioStreamSubscription = stream.listen((Uint8List data) {
      _webSocketService.send(data);
    });

    setState(() => _isRecording = true);
  }

  // async stop recording mic
  Future<void> _stopStreaming() async {
    await _audioStreamSubscription?.cancel();
    await _audioRecorder.stop();
    
    setState(() => _isRecording = false);
  }

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<WebSocketStatus>(
      stream: _webSocketService.status,
      initialData: _webSocketService.currentStatus,
      builder: (context, snapshot) {
        final status = snapshot.data!;

        switch (status) {
          case WebSocketStatus.disconnected:
            return const Center(
              child: Text('Disconnected'),
            );

          case WebSocketStatus.connecting:
            return const Center(
              child: CircularProgressIndicator(),
            );

          case WebSocketStatus.connected:
            return Scaffold(
              appBar: AppBar(
                title: const Text('Audio Streamer'),
                centerTitle: true,
              ),
              body: Center(
                child: ElevatedButton.icon(
                  onPressed: _toggleStreaming,
                  icon: Icon(_isRecording ? Icons.stop : Icons.mic),
                  label: Text(_isRecording ? 'Stop Streaming' : 'Start Streaming'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: _isRecording ? Colors.red : Colors.green,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
                    textStyle: const TextStyle(fontSize: 18),
                  ),
                ),
              ),
            );

          case WebSocketStatus.error:
            return const Center(
              child: Text('Connection error'),
            );
        }
      },
    );
  }
}