import 'package:flutter/material.dart';

import '/screens/audio_stream_screen.dart';

void main() {
  runApp( AudioStreamApp() );
}

class AudioStreamApp extends StatelessWidget {
  const AudioStreamApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Chord Detector',
      theme: ThemeData(primarySwatch: Colors.blue),
      home: const AudioStreamScreen(),
    );
  }
}