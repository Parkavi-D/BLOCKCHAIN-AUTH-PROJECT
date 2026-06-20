// project/backend/blockchain/Migrations.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.17;

contract Migrations {
  address public owner;
  uint public last_completed_migration;

  constructor() {
    owner = msg.sender;
  }

  modifier onlyOwner() {
    require(msg.sender == owner, "Only owner can migrate.");
    _;
  }

  function setCompleted(uint completed) public onlyOwner {
    last_completed_migration = completed;
  }
}