var historyTab = config('clipboard_tab');
if (historyTab) tab(historyTab);

function describe(row) {
  var item = getItem(row);
  var image = '';
  for (var mime in item) {
    if (mime.indexOf('image/') === 0 && (!image || mime === 'image/png')) image = mime;
  }
  var uris = item['text/uri-list'] ? str(item['text/uri-list']) : '';
  var text = item['text/plain'] ? str(item['text/plain']) : '';
  if (uris.indexOf('file://') === 0) return {kind: 'file', text: uris, data: item['text/uri-list']};
  if (text) return {kind: 'text', text: text, data: item['text/plain']};
  if (image) return {kind: 'image', text: '', data: item[image], mime: image};
  return null;
}

function idOf(entry) {
  return entry.kind + ':' + sha1sum(entry.data);
}

function rowOf(id) {
  for (var row = 0; row < size(); ++row) {
    var entry = describe(row);
    if (entry && idOf(entry) === id) return row;
  }
  return -1;
}
