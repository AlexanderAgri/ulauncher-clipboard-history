var entries = [];
for (var row = 0; row < size(); ++row) {
  var entry = describe(row);
  if (entry) entries.push({id: idOf(entry), kind: entry.kind, text: entry.text.slice(0, 5000)});
}
print(JSON.stringify(entries));
