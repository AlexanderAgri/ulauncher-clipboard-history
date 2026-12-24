(function () {
  var hint = 'x-kde-passwordManagerHint';
  var extraFormats = [hint, 'text/uri-list', 'x-special/gnome-copied-files', 'image/png'];
  var saveFormats = global.clipboardFormatsToSave;
  var clipboardChanged = global.onClipboardChanged;

  function normalize(value) {
    return String(value).toLowerCase().replace(/[^a-z0-9]/g, '');
  }

  function isBlocked() {
    if (str(data(hint)) === 'secret') return true;
    var titles = normalize(currentWindowTitle()) + ' ' + normalize(str(data(mimeWindowTitle)));
    for (var i = 0; i < PARAMS.blocked.length; ++i) {
      if (titles.indexOf(PARAMS.blocked[i]) >= 0) return true;
    }
    if (!PARAMS.blocked.length) return false;
    var owner = execute.apply(this, ['python3', PARAMS.helper].concat(PARAMS.blocked));
    return Boolean(owner && owner.exit_code === 10);
  }

  global.clipboardFormatsToSave = function () {
    var formats = saveFormats();
    return formats.concat(extraFormats.filter(function (format) { return formats.indexOf(format) < 0; }));
  };

  global.onClipboardChanged = function () {
    if (!isBlocked()) clipboardChanged();
  };
})();
