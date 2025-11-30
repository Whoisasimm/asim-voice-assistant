import sys
import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
import datetime


# Initialize the recognizer with optimized settings
listener = sr.Recognizer()

# AGGRESSIVE TUNING FOR MAXIMUM ACCURACY
# Lower energy threshold = more sensitive to quiet speech
listener.energy_threshold = 300  # Default is ~4000, lower = more sensitive
listener.dynamic_energy_threshold = True  # Automatically adjusts to ambient noise
listener.dynamic_energy_adjustment_damping = 0.15  # Faster adaptation
listener.dynamic_energy_ratio = 1.5  # More aggressive threshold adjustment
listener.pause_threshold = 0.8  # Wait 0.8s of silence before considering phrase complete
listener.phrase_threshold = 0.3  # Minimum seconds of speaking required
listener.non_speaking_duration = 0.5  # Seconds of non-speaking audio to keep on both sides


def setup_engine():
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    
    # Configure speech rate and volume for clarity
    engine.setProperty('rate', 175)  # Slightly slower for better clarity
    engine.setProperty('volume', 0.9)  # Near-max volume
    
    # Try to use a female voice if available
    if len(voices) > 1:
        engine.setProperty('voice', voices[1].id)
    return engine


engine = setup_engine()


def talk(text):
    # Convert text to speech and print to console
    print("Asim:", text)
    engine.say(text)
    engine.runAndWait()


def take_command():
    """Listen to user's voice with MAXIMUM accuracy settings.
    Returns the recognized command (lowercased) or empty string.
    """
    command = ""
    try:
        with sr.Microphone(sample_rate=48000, chunk_size=2048) as source:
            # AGGRESSIVE AMBIENT NOISE CALIBRATION
            print("\n🎤 Calibrating... (stay silent for 1 second)")
            listener.adjust_for_ambient_noise(source, duration=1.0)
            
            print(f"✅ Ready! Energy threshold: {listener.energy_threshold:.0f}")
            print("🗣️  Listening... (speak clearly)")
            
            # Listen with extended timeouts for better capture
            # No timeout on initial listening, 10 second phrase limit
            voice = listener.listen(source, timeout=None, phrase_time_limit=10)
            
            print("🔄 Processing audio...")
            
            # Use Google Speech Recognition with show_all for debugging
            command = listener.recognize_google(voice, language='en-US', show_all=False)
            command = command.lower()
            
            print(f"📝 Recognized: '{command}'")
            
            if 'asim' in command:
                command = command.replace('asim', '').strip()
                print(f"✨ Command extracted: '{command}'")
            else:
                # Wake word not detected
                print("⚠️  Wake word 'Asim' not detected, ignoring...")
                command = ""
                
    except sr.WaitTimeoutError:
        print("⏱️  Listening timed out (no speech detected).")
    except sr.UnknownValueError:
        print("❌ Could not understand audio. Speak louder and clearer.")
    except sr.RequestError as e:
        print(f"🌐 Network error: {e}. Check your internet connection.")
    except OSError as e:
        print(f"🎙️  Microphone error: {e}")
        print("   → Check if microphone is connected and not being used by another app")
    except Exception as e:
        print(f"⚠️  Unexpected error: {e}")
    
    return command


def run_alexa():
    """Process the command and respond accordingly."""
    command = take_command()
    if not command:
        return

    try:
        if 'play' in command:
            song = command.replace('play', '').strip()
            if song:
                talk(f"Playing {song}")
                pywhatkit.playonyt(song)
            else:
                talk("What would you like me to play?")
                
        elif 'time' in command:
            now = datetime.datetime.now().strftime('%I:%M %p')
            talk(f"The current time is {now}")
            
        elif 'who is' in command or 'who the heck is' in command:
            person = command.replace('who the heck is', '').replace('who is', '').strip()
            if person:
                try:
                    print(f"🔍 Searching Wikipedia for: {person}")
                    info = wikipedia.summary(person, sentences=2, auto_suggest=True)
                    print(f"📖 {info}")
                    talk(info)
                except wikipedia.DisambiguationError as e:
                    options = ', '.join(e.options[:3])
                    talk(f"There are multiple results. Did you mean: {options}?")
                except wikipedia.PageError:
                    talk(f"I couldn't find information about {person}")
                except Exception as e:
                    print(f"Wikipedia error: {e}")
                    talk("Sorry, I had trouble searching for that.")
            else:
                talk("Who do you want to know about?")
                
        elif 'date' in command:
            talk("Sorry, I have a headache today.")
            
        elif 'are you single' in command:
            talk("I am in a relationship with Wi-Fi.")
            
        elif 'joke' in command:
            joke = pyjokes.get_joke()
            print(f"😄 {joke}")
            talk(joke)
            
        elif 'stop' in command or 'exit' in command or 'quit' in command:
            talk("Goodbye!")
            sys.exit(0)
            
        else:
            talk("I can play songs, tell time, search Wikipedia, or tell jokes. What would you like?")
            
    except Exception as e:
        print(f"❌ Error processing command: {e}")
        talk("Sorry, something went wrong.")


def main():
    """Main loop with startup diagnostics and graceful exit."""
    print("\n" + "="*60)
    print("🎙️  ASIM VOICE ASSISTANT - ULTRA MODE")
    print("="*60)
    print("\n📋 Configuration:")
    print(f"   • Energy threshold: {listener.energy_threshold}")
    print(f"   • Dynamic adjustment: {listener.dynamic_energy_threshold}")
    print(f"   • Pause threshold: {listener.pause_threshold}s")
    print("\n💡 Tips for best recognition:")
    print("   1. Speak clearly and at normal volume")
    print("   2. Say 'Asim' before each command")
    print("   3. Reduce background noise if possible")
    print("   4. Wait for '🗣️ Listening...' prompt")
    print("   5. Say 'Asim stop' to exit")
    print("\n" + "="*60 + "\n")
    
    # Test microphone access
    try:
        with sr.Microphone() as source:
            print("✅ Microphone detected and accessible")
    except OSError as e:
        print(f"❌ Microphone error: {e}")
        print("   Please check your microphone connection and permissions.")
        return
    
    try:
        talk("Hello, I'm Asim. I'm ready and listening in ultra mode.")
        
        while True:
            run_alexa()
            
    except KeyboardInterrupt:
        print("\n\n🛑 Interrupted by user")
        talk("Goodbye.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        talk("I encountered a critical error. Shutting down.")
        sys.exit(1)


if __name__ == '__main__':
    main()