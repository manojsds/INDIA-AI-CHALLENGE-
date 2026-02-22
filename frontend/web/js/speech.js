// Web Speech API Bridge
let recognitionInstance;
let dartCallback = null;
let currentLanguage = 'en-IN';

function initializeSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.error('Web Speech API not supported');
        return false;
    }
    
    recognitionInstance = new SpeechRecognition();
    recognitionInstance.continuous = false;
    recognitionInstance.interimResults = true;
    recognitionInstance.language = currentLanguage;
    
    console.log('Speech Recognition initialized successfully');
    return true;
}

function startListening() {
    if (!recognitionInstance) {
        initializeSpeechRecognition();
    }
    
    let finalTranscript = '';
    let interimTranscript = '';
    
    recognitionInstance.onstart = function() {
        console.log('Speech recognition started');
    };
    
    recognitionInstance.onresult = function(event) {
        interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            
            if (event.results[i].isFinal) {
                finalTranscript += transcript + ' ';
            } else {
                interimTranscript += transcript;
            }
        }
        
        // Log for debugging
        console.log('Interim:', interimTranscript, 'Final:', finalTranscript);
        
        // Call Dart callback if available
        if (dartCallback) {
            dartCallback({
                type: 'interim',
                transcript: interimTranscript
            });
        }
        
        // Send final results
        if (finalTranscript) {
            console.log('Final transcript captured:', finalTranscript);
            if (dartCallback) {
                dartCallback({
                    type: 'final',
                    transcript: finalTranscript.trim()
                });
            }
        }
    };
    
    recognitionInstance.onerror = function(event) {
        console.error('Speech recognition error', event.error);
        if (dartCallback) {
            dartCallback({
                type: 'error',
                error: event.error
            });
        }
    };
    
    recognitionInstance.onend = function() {
        console.log('Speech recognition ended');
        // Fallback: if we never got a final transcript, send interim as final
        if (!finalTranscript && interimTranscript) {
            if (dartCallback) {
                dartCallback({
                    type: 'final',
                    transcript: interimTranscript.trim()
                });
            }
        }
        if (dartCallback) {
            dartCallback({
                type: 'end'
            });
        }
    };
    
    recognitionInstance.start();
}

function stopListening() {
    if (recognitionInstance) {
        recognitionInstance.stop();
    }
}

function setLanguage(locale) {
    if (locale && typeof locale === 'string') {
        currentLanguage = locale;
        if (recognitionInstance) {
            recognitionInstance.language = currentLanguage;
        }
    }
}

// Register Dart callback function
function registerDartCallback(callback) {
    dartCallback = callback;
    console.log('Dart callback registered');
}

// Export for Dart
window.speechRecognitionAPI = {
    initialize: initializeSpeechRecognition,
    start: startListening,
    stop: stopListening,
    registerCallback: registerDartCallback,
    setLanguage: setLanguage
};

console.log('Speech API initialized and exposed to window');
