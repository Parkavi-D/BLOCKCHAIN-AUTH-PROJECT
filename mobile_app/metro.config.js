const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// This helps bypass some symlink/external issues on Windows
config.resolver.unstable_enablePackageExports = false; 

module.exports = config;