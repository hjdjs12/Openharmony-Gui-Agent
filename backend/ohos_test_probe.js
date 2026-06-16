const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const modulePath = path.join(root, 'entry');

const candidates = {
  targetHapPath: path.join(modulePath, 'build', 'default', 'outputs', 'default', 'entry-default-signed.hap'),
  testOutputDir: path.join(modulePath, 'build', 'default', 'outputs', 'ohosTest'),
  testIntermediatesDir: path.join(modulePath, '.test', 'default', 'intermediates', 'ohosTest'),
  projectTestIntermediatesDir: path.join(root, '.test', 'default', 'intermediates', 'ohosTest'),
};

const result = {
  root,
  modulePath,
  exists: {},
};

for (const [key, value] of Object.entries(candidates)) {
  result.exists[key] = {
    path: value,
    exists: fs.existsSync(value),
  };
}

console.log(JSON.stringify(result, null, 2));
