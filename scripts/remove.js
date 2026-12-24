var wanted = PARAMS.ids;
var removed = 0;
for (var row = size() - 1; row >= 0; --row) {
  var entry = describe(row);
  if (wanted !== null && (!entry || wanted.indexOf(idOf(entry)) < 0)) continue;
  try {
    remove(row);
    ++removed;
  } catch (e) {}
}
print(String(removed));
