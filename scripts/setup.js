var others = commands().filter(function (command) { return command.name !== PARAMS.name; });
others.unshift({name: PARAMS.name, cmd: PARAMS.filter, isScript: true, enable: true});
setCommands(others);
config('maxitems', PARAMS.maxItems);
var installed = commands().some(function (command) {
  return command.name === PARAMS.name && command.isScript && command.enable && command.cmd === PARAMS.filter;
});
print(installed ? 'ok' : 'failed');
