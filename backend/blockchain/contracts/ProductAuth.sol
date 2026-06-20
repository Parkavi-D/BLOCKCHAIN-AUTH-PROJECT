// project/backend/blockchain/ProductAuth.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.17;

contract ProductAuth {
    address public admin;
    uint public productCount;

    // Product struct
    struct Product {
        uint id;
        string name;
        string batchLabel;
        string mfgDate;
        string expDate;
        string departureDate;
        string nfcUID; 
        address manufacturer;
        uint createdOn;
    }

    // Manufacturer struct
    struct Manufacturer {
        string name;
        string proofDoc; 
        bool isApproved;
    }

    // Movement struct (Supply Chain Scan)
    struct Movement {
        string scannerRole; 
        string batchInfo;   
        address scannerAddress;
        uint timestamp;
    }

    // --- State Variables ---
    mapping(address => Manufacturer) public manufacturers;
    mapping(uint => Product) public products;
    mapping(uint => Movement[]) public productMovements;
    
    // NEW: Array to track addresses waiting for approval (The Queue)
    address[] public pendingAddresses;

    constructor() {
        admin = msg.sender; 
    }

    // --- Modifiers ---
    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this.");
        _;
    }

    modifier onlyApprovedManufacturer() {
        require(manufacturers[msg.sender].isApproved, "Only approved manufacturers can call this.");
        _;
    }

    // --- Manufacturer Registration ---
    function registerManufacturer(string memory _name, string memory _proofDoc) public {
        // Ensure they aren't already registered/approved to prevent duplicates in the queue
        require(keccak256(abi.encodePacked(manufacturers[msg.sender].name)) == keccak256(abi.encodePacked("")), "Manufacturer already registered.");
        
        manufacturers[msg.sender] = Manufacturer(_name, _proofDoc, false);
        pendingAddresses.push(msg.sender); // Add to the Admin review list
    }

    // --- Admin Approval ---
    function approveManufacturer(address _wallet) public onlyAdmin {
        require(keccak256(abi.encodePacked(manufacturers[_wallet].name)) != keccak256(abi.encodePacked("")), "Manufacturer not registered.");
        
        manufacturers[_wallet].isApproved = true;

        // Remove the address from the pending queue after approval
        for (uint i = 0; i < pendingAddresses.length; i++) {
            if (pendingAddresses[i] == _wallet) {
                pendingAddresses[i] = pendingAddresses[pendingAddresses.length - 1];
                pendingAddresses.pop();
                break;
            }
        }
    }

    // --- Admin Queue View ---
    function getPendingManufacturers() public view returns (address[] memory) {
        return pendingAddresses;
    }

    function getManufacturer(address _wallet) public view returns (string memory name, string memory proofDoc, bool isApproved) {
        Manufacturer storage m = manufacturers[_wallet];
        return (m.name, m.proofDoc, m.isApproved);
    }

    // --- Product Registration ---
    function registerProduct(
        string memory _name,
        string memory _batchLabel,
        string memory _mfgDate,
        string memory _expDate,
        string memory _departureDate,
        string memory _nfcUID
    ) public onlyApprovedManufacturer {
        productCount++;
        uint newId = productCount;
        products[newId] = Product(
            newId,
            _name,
            _batchLabel,
            _mfgDate,
            _expDate,
            _departureDate,
            _nfcUID,
            msg.sender,
            block.timestamp
        );

        // Record initial departure scan
        string memory initialInfo = string(abi.encodePacked("Product departed from Manufacturer on ", _departureDate));
        productMovements[newId].push(Movement(
            "Manufacturer",
            initialInfo,
            msg.sender,
            block.timestamp
        ));
    }

    // --- Movement/Scan Recording ---
    function recordMovement(
        uint _productId,
        string memory _role,
        string memory _info 
    ) public {
        require(products[_productId].id != 0, "Product does not exist.");

        productMovements[_productId].push(Movement(
            _role,
            _info,
            msg.sender,
            block.timestamp
        ));
    }

    // --- Get Product Info ---
    function getProduct(uint _id) public view returns (
        uint id,
        string memory name,
        string memory batchLabel,
        string memory mfgDate,
        string memory expDate,
        string memory departureDate,
        string memory nfcUID,
        address manufacturer,
        uint createdOn
    ) {
        Product storage p = products[_id];
        return (p.id, p.name, p.batchLabel, p.mfgDate, p.expDate, p.departureDate, p.nfcUID, p.manufacturer, p.createdOn);
    }

    // --- Get Supply Chain Movements ---
    function getMovements(uint _productId) public view returns (
        string[] memory roles,
        string[] memory infos,
        address[] memory scannerAddresses,
        uint[] memory timestamps
    ) {
        Movement[] memory scans = productMovements[_productId];
        roles = new string[](scans.length);
        infos = new string[](scans.length);
        scannerAddresses = new address[](scans.length);
        timestamps = new uint[](scans.length);

        for (uint i = 0; i < scans.length; i++) {
            roles[i] = scans[i].scannerRole;
            infos[i] = scans[i].batchInfo;
            scannerAddresses[i] = scans[i].scannerAddress;
            timestamps[i] = scans[i].timestamp;
        }
        return (roles, infos, scannerAddresses, timestamps);
    }
}