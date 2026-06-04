function startListening() {
  const recognition = new webkitSpeechRecognition() || new SpeechRecognition();
  recognition.lang = 'en-US';
  recognition.start();
  recognition.onresult = function(event) {
    const transcript = event.results[0][0].transcript;
    const output = window.parent.document.querySelector('textarea');
    output.value = transcript;
    output.dispatchEvent(new Event('input', { bubbles: true }));
  };
}
