// Govt ID OCR Bridge (Web only)
window.panOcrAPI = {
  start: function(callback) {
    try {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*';
      input.onchange = function(event) {
        const file = event.target.files && event.target.files[0];
        if (!file) {
          callback({ status: 'error', error: 'No file selected' });
          return;
        }
        const reader = new FileReader();
        reader.onload = function() {
          const dataUrl = reader.result;
          if (!window.Tesseract) {
            callback({ status: 'error', error: 'OCR library not available' });
            return;
          }
          window.Tesseract.recognize(dataUrl, 'eng')
            .then(function(result) {
              const text = (result.data && result.data.text) ? result.data.text : '';
              callback({ status: 'ok', text: text });
            })
            .catch(function(err) {
              callback({ status: 'error', error: String(err) });
            });
        };
        reader.readAsDataURL(file);
      };
      input.click();
    } catch (e) {
      callback({ status: 'error', error: String(e) });
    }
  }
};
