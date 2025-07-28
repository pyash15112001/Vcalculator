# voice_scientific_calculator.py
import math
import re
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Optional, Union
import threading

try:
    import speech_recognition as sr
    import pyttsx3
    HAVE_AUDIO = True
except ImportError:
    HAVE_AUDIO = False

class VoiceCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Scientific Calculator")
        self.root.geometry("600x700")
        self.root.resizable(False, False)
        
        self.audio_available = HAVE_AUDIO
        self.listening = False
        self.setup_gui()
        self.setup_audio()
        self.setup_math_functions()
        
    def setup_gui(self):
        """Create all GUI components"""
        # Style configuration
        style = ttk.Style()
        style.configure('TButton', font=('Arial', 12), padding=5)
        style.configure('TLabel', font=('Arial', 12))
        style.configure('TEntry', font=('Arial', 16))
        
        # Main frames
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Display frame
        display_frame = ttk.Frame(main_frame)
        display_frame.pack(fill=tk.X, pady=5)
        
        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(display_frame, textvariable=self.entry_var, 
                             font=('Arial', 20), justify='right')
        self.entry.pack(fill=tk.X, ipady=10)
        
        # Voice control frame
        voice_frame = ttk.LabelFrame(main_frame, text="Voice Control", padding=10)
        voice_frame.pack(fill=tk.X, pady=5)
        
        self.voice_btn = ttk.Button(voice_frame, text="🎤 Start Listening", 
                                  command=self.toggle_listening)
        self.voice_btn.pack(side=tk.LEFT, padx=5)
        
        self.audio_status = ttk.Label(voice_frame, 
                                    text="Audio: " + ("Available" if self.audio_available else "Not Available"),
                                    foreground="green" if self.audio_available else "red")
        self.audio_status.pack(side=tk.LEFT, padx=5)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scientific buttons
        sci_buttons = [
            ('sin', 'cos', 'tan', '√', '^'),
            ('asin', 'acos', 'atan', 'log', 'ln'),
            ('π', 'e', '(', ')', 'C'),
            ('7', '8', '9', '/', '⌫'),
            ('4', '5', '6', '*', 'Help'),
            ('1', '2', '3', '-', '='),
            ('0', '.', '±', '+', 'Exit')
        ]
        
        for row in sci_buttons:
            f = ttk.Frame(buttons_frame)
            f.pack(fill=tk.X, pady=2)
            for text in row:
                btn = ttk.Button(f, text=text, width=8,
                                command=lambda t=text: self.on_button_click(t))
                btn.pack(side=tk.LEFT, padx=2, expand=True)
                if text == '=':
                    btn.configure(style='Accent.TButton')
        
        # History/Output
        output_frame = ttk.LabelFrame(main_frame, text="History", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, 
                                                   height=8,
                                                   font=('Arial', 12),
                                                   state='disabled')
        self.output_text.pack(fill=tk.BOTH)
    
    def setup_audio(self):
        """Initialize audio components"""
        if self.audio_available:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)
                voices = self.engine.getProperty('voices')
                self.engine.setProperty('voice', voices[1].id)
            except Exception as e:
                self.audio_available = False
                self.audio_status.config(text="Audio: Failed", foreground="red")
                messagebox.showerror("Audio Error", f"Could not initialize audio: {e}")
    
    def setup_math_functions(self):
        """Configure all supported math operations"""
        self.math_functions = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
            'log': math.log10, 'ln': math.log, 'sqrt': math.sqrt,
            'pi': math.pi, 'e': math.e
        }
        
        self.command_mappings = {
            'plus': '+', 'add': '+', 'minus': '-', 'subtract': '-',
            'times': '*', 'multiply': '*', 'x': '*',
            'divided by': '/', 'divide': '/', 'over': '/',
            'power': '^', 'raised to': '^',
            'square root': '√', 'sine': 'sin', 'cosine': 'cos',
            'tangent': 'tan', 'logarithm': 'log', 'natural log': 'ln',
            'pi': 'π', 'exponential': 'e',
            'left parenthesis': '(', 'right parenthesis': ')',
            'point': '.', 'negative': '±'
        }
    
    def speak(self, text: str):
        """Output text as speech"""
        if self.audio_available and not self.listening:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                self.log_output(f"Speech error: {e}")
    
    def log_output(self, text: str):
        """Add text to history output"""
        self.output_text.config(state='normal')
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state='disabled')
    
    def toggle_listening(self):
        """Toggle voice listening mode"""
        if not self.audio_available:
            messagebox.showwarning("Audio Unavailable", 
                                 "Audio features are not available. Using text input only.")
            return
        
        if not self.listening:
            self.listening = True
            self.voice_btn.config(text="🔴 Stop Listening")
            threading.Thread(target=self.listen, daemon=True).start()
        else:
            self.listening = False
            self.voice_btn.config(text="🎤 Start Listening")
    
    def listen(self):
        """Listen for voice input"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                self.log_output("Listening... (speak now)")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
            
            text = self.recognizer.recognize_google(audio).lower()
            self.log_output(f"You said: {text}")
            self.process_voice_command(text)
        except sr.UnknownValueError:
            self.log_output("Could not understand audio")
        except sr.RequestError as e:
            self.log_output(f"Could not request results; check internet connection. Error: {e}")
        except Exception as e:
            self.log_output(f"Listening error: {e}")
        finally:
            self.listening = False
            self.root.after(0, lambda: self.voice_btn.config(text="🎤 Start Listening"))
    
    def process_voice_command(self, command: str):
        """Process voice command and update display"""
        if not command:
            return
            
        command = command.strip().lower()
        
        # Handle special commands
        if command in ('exit', 'quit', 'close'):
            self.root.quit()
            return
        if command in ('help', 'what can i say'):
            self.show_help()
            return
        if command in ('clear', 'cancel'):
            self.entry_var.set('')
            return
            
        # Replace spoken words with math symbols
        for word, symbol in self.command_mappings.items():
            command = command.replace(word, symbol)
            
        # Handle special cases
        if '√' in command:
            command = command.replace('√', 'sqrt(') + ')'
            
        self.root.after(0, lambda: self.entry_var.set(self.entry_var.get() + command))
    
    def on_button_click(self, button_text: str):
        """Handle button clicks"""
        current = self.entry_var.get()
        
        if button_text == 'C':
            self.entry_var.set('')
        elif button_text == '⌫':
            self.entry_var.set(current[:-1])
        elif button_text == '±':
            if current.startswith('-'):
                self.entry_var.set(current[1:])
            else:
                self.entry_var.set('-' + current)
        elif button_text == '=':
            self.calculate()
        elif button_text == 'Help':
            self.show_help()
        elif button_text == 'Exit':
            self.root.quit()
        elif button_text == '√':
            self.entry_var.set(current + 'sqrt(')
        elif button_text == 'π':
            self.entry_var.set(current + 'pi')
        elif button_text == 'e':
            self.entry_var.set(current + 'e')
        else:
            self.entry_var.set(current + button_text)
    
    def calculate(self):
        """Calculate the current expression"""
        expression = self.entry_var.get()
        if not expression:
            return
            
        try:
            # Replace display symbols with math symbols
            expr = expression.replace('^', '**').replace('√', 'sqrt')
            expr = expr.replace('π', 'pi').replace('e', 'math.e')
            
            # Security check
            allowed_names = {**self.math_functions, 'math': math, '__builtins__': None}
            code = compile(expr, '<string>', 'eval')
            
            for name in code.co_names:
                if name not in allowed_names and not name.replace('.', '').isdigit():
                    raise ValueError(f"Function '{name}' not allowed")
            
            result = eval(code, {'__builtins__': None}, allowed_names)
            
            # Format result
            if isinstance(result, (int, float)):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)
                
                self.log_output(f"{expression} = {result}")
                self.entry_var.set(str(result))
                if self.audio_available:
                    self.speak(f"The result is {result}")
            else:
                self.log_output(f"{expression} = {result}")
                
        except ZeroDivisionError:
            self.log_output("Error: Cannot divide by zero")
            self.speak("Cannot divide by zero")
        except Exception as e:
            self.log_output(f"Error: {str(e)}")
            self.speak(f"Error in calculation")
    
    def show_help(self):
        """Show help dialog"""
        help_text = """
        Voice Commands:
        - Basic math: "2 plus 3", "10 minus 4", "5 times 6", "20 divided by 5"
        - Exponents: "2 raised to 5", "3 power 4"
        - Scientific: 
          * "sine of pi over 2"
          * "square root of 16"
          * "logarithm of 100"
          * "natural log of 10"
        - Constants: "pi", "exponential"
        - Special: "clear", "help", "exit"
        
        Button Functions:
        - Standard calculator buttons
        - Scientific functions (sin, cos, tan, etc.)
        - Voice control button for hands-free operation
        """
        messagebox.showinfo("Help", help_text.strip())
        self.speak("Here are some example commands you can try")

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceCalculatorApp(root)
    
    # Configure accent button style
    style = ttk.Style()
    style.configure('Accent.TButton', foreground='white', background='#0078d7')
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        root.quit()