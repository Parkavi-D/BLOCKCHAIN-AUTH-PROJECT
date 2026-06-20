module.exports = {
  /**
   * Networks define how you connect to your Ethereum client (Ganache).
   * The 'development' name is special - truffle uses it by default.
   */
  networks: {
    development: {
      host: "127.0.0.1",     // Localhost
      port: 7545,            // Standard Ganache GUI port
      network_id: "*",       // Match any network id
    },
  },

  // Set default mocha options here, use special reporters, etc.
  mocha: {
    // timeout: 100000
  },

  // Configure your compilers
  compilers: {
    solc: {
      version: "0.8.17",      // Matches the pragma in your ProductAuth.sol
      settings: {
        optimizer: {
          enabled: true,
          runs: 200
        }
      }
    }
  },

  // Enable this if you want to use Truffle's internal database for tracking
  db: {
    enabled: false
  }
};