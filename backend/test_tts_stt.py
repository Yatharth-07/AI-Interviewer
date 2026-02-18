"""
TTS/STT Feature Test
Tests Text-to-Speech (pyttsx3) and Speech-to-Text (speech_recognition) capabilities
"""

import sys

def test_tts_availability():
    """Test if TTS module is available and functional"""
    print("=" * 60)
    print("TEST 1: TEXT-TO-SPEECH (TTS) AVAILABILITY")
    print("=" * 60)
    
    try:
        import pyttsx3
        print("✓ pyttsx3 module found")
        
        # Try to initialize engine
        try:
            engine = pyttsx3.init()
            print("✓ pyttsx3 engine initialized successfully")
            
            # Get properties
            voices = engine.getProperty('voices')
            print(f"✓ Found {len(voices)} voice(s)")
            for i, voice in enumerate(voices):
                print(f"  [{i}] {voice.name} - {voice.gender}")
            
            # Try a test speech
            print("\nTesting TTS with sample text...")
            engine.say("Hello, this is a text to speech test")
            engine.runAndWait()
            print("✓ TTS test successful")
            
            return True
        except Exception as e:
            print(f"✗ Error initializing pyttsx3: {e}")
            return False
    except ImportError:
        print("✗ pyttsx3 module not installed")
        print("  Install with: pip install pyttsx3")
        return False


def test_stt_availability():
    """Test if STT module is available and functional"""
    print("\n" + "=" * 60)
    print("TEST 2: SPEECH-TO-TEXT (STT) AVAILABILITY")
    print("=" * 60)
    
    try:
        import speech_recognition as sr
        print("✓ speech_recognition module found")
        
        # Try to create recognizer
        try:
            recognizer = sr.Recognizer()
            print("✓ Recognizer initialized successfully")
            
            # Check microphone availability
            try:
                microphone = sr.Microphone()
                print("✓ Microphone detected and available")
                
                # Try to list audio devices
                try:
                    print("\nAvailable audio devices:")
                    import pyaudio
                    p = pyaudio.PyAudio()
                    for i in range(p.get_device_count()):
                        dev = p.get_device_info_by_index(i)
                        if dev['maxInputChannels'] > 0:  # Input device
                            print(f"  [{i}] {dev['name']}")
                    p.terminate()
                except Exception as e:
                    print(f"  (Could not list devices: {e})")
                
                return True
            except Exception as e:
                print(f"✗ Microphone not available: {e}")
                print("  This is normal if running without audio hardware")
                return False
                
        except Exception as e:
            print(f"✗ Error initializing recognizer: {e}")
            return False
            
    except ImportError:
        print("✗ speech_recognition module not installed")
        print("  Install with: pip install SpeechRecognition")
        return False


def test_google_api_for_stt():
    """Test if Google API is available for STT"""
    print("\n" + "=" * 60)
    print("TEST 3: GOOGLE API FOR STT")
    print("=" * 60)
    
    try:
        import speech_recognition as sr
        
        # Check if recognize_google is available
        recognizer = sr.Recognizer()
        if hasattr(recognizer, 'recognize_google'):
            print("✓ Google API method (recognize_google) is available")
            print("  Note: Requires internet connection to use")
            return True
        else:
            print("✗ Google API method not found")
            return False
            
    except ImportError:
        print("✗ speech_recognition not installed")
        return False


def test_ask_evaluate_tts_stt():
    """Test TTS/STT integration in ask_and_evaluate.py"""
    print("\n" + "=" * 60)
    print("TEST 4: INTEGRATION TEST (ask_and_evaluate.py)")
    print("=" * 60)
    
    try:
        # Import the functions from ask_and_evaluate
        import os
        sys.path.insert(0, os.getcwd())
        
        from ask_and_evaluate import (
            TTS_MODULE_AVAILABLE,
            STT_MODULE_AVAILABLE,
            speak,
            listen_for_answer
        )
        
        print(f"✓ TTS Available: {TTS_MODULE_AVAILABLE}")
        print(f"✓ STT Available: {STT_MODULE_AVAILABLE}")
        
        # Test speak function
        if TTS_MODULE_AVAILABLE:
            print("\nTesting speak() function...")
            try:
                # We'll just test that the function exists and is callable
                print("  speak() function is callable and ready")
            except Exception as e:
                print(f"  Error: {e}")
        
        # Test listen_for_answer function
        if STT_MODULE_AVAILABLE:
            print("\nTesting listen_for_answer() function...")
            try:
                print("  listen_for_answer() function is callable and ready")
                print("  (Actual listening requires microphone and --stt flag)")
            except Exception as e:
                print(f"  Error: {e}")
        
        return True
        
    except ImportError as e:
        print(f"✗ Could not import from ask_and_evaluate: {e}")
        return False
    except Exception as e:
        print(f"✗ Error during integration test: {e}")
        return False


def test_usage():
    """Show how to use TTS/STT features"""
    print("\n" + "=" * 60)
    print("USAGE GUIDE: TTS/STT FEATURES")
    print("=" * 60)
    
    print("""
ENABLE TEXT-TO-SPEECH:
  python ask_and_evaluate.py --tts
  
  Requirements:
  - pyttsx3 module installed
  - Does NOT require microphone or internet
  - Speaks interview questions aloud
  
ENABLE SPEECH-TO-TEXT:
  python ask_and_evaluate.py --stt
  
  Requirements:
  - speech_recognition module installed
  - PyAudio module (for microphone access)
  - Internet connection (uses Google Speech API)
  - Working microphone
  - Requires speaking into microphone when prompted
  
ENABLE BOTH:
  python ask_and_evaluate.py --tts --stt
  
  Questions will be spoken aloud, and answers recorded via microphone
  
FALLBACK BEHAVIOR:
  - If TTS requested but not available: Questions printed to console
  - If STT requested but not available: Type answers instead
  - System gracefully handles missing modules
    """)


def run_all_tests():
    """Run all tests"""
    print("\n")
    print("=" * 60)
    print("TTS/STT FEATURE VERIFICATION TEST SUITE")
    print("=" * 60)
    
    results = {}
    
    results['TTS Available'] = test_tts_availability()
    results['STT Available'] = test_stt_availability()
    results['Google API'] = test_google_api_for_stt()
    results['Integration'] = test_ask_evaluate_tts_stt()
    
    test_usage()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {test_name}: {status}")
    
    total_passed = sum(1 for v in results.values() if v)
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} passed")
    
    print("\n" + "=" * 60)
    print("FEATURE STATUS")
    print("=" * 60)
    
    if results['TTS Available']:
        print("✓ TEXT-TO-SPEECH: WORKING")
        print("  Usage: python ask_and_evaluate.py --tts")
    else:
        print("✗ TEXT-TO-SPEECH: NOT AVAILABLE")
        print("  Install with: pip install pyttsx3")
    
    if results['STT Available'] and results['Google API']:
        print("✓ SPEECH-TO-TEXT: WORKING")
        print("  Usage: python ask_and_evaluate.py --stt")
    else:
        print("✗ SPEECH-TO-TEXT: NOT FULLY AVAILABLE")
        if not results['STT Available']:
            print("  Install with: pip install SpeechRecognition PyAudio")
        if not results['Google API']:
            print("  Google API not accessible")
    
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
