// SPDX-License-Identifier: MIT
pragma solidity ^0.8.13;

// Minimal stand-ins for ERC20 tokens and a Uniswap V2 factory/pair, used only by the
// dashboard demo on a local anvil chain. Pairs expose the same getReserves() and emit the
// same PairCreated / Sync events the scanner reads; reserves are set directly instead of
// through swaps.

contract MockToken {
    string public symbol;
    uint8 public decimals;

    constructor(string memory _symbol, uint8 _decimals) {
        symbol = _symbol;
        decimals = _decimals;
    }
}

contract MockPair {
    address public immutable token0;
    address public immutable token1;
    address public immutable factory;
    uint112 private reserve0;
    uint112 private reserve1;
    uint32 private blockTimestampLast;

    event Sync(uint112 reserve0, uint112 reserve1);

    constructor(address _token0, address _token1) {
        token0 = _token0;
        token1 = _token1;
        factory = msg.sender;
    }

    function getReserves() external view returns (uint112, uint112, uint32) {
        return (reserve0, reserve1, blockTimestampLast);
    }

    function setReserves(uint112 _reserve0, uint112 _reserve1) external {
        reserve0 = _reserve0;
        reserve1 = _reserve1;
        blockTimestampLast = uint32(block.timestamp);
        emit Sync(_reserve0, _reserve1);
    }
}

contract MockFactory {
    address[] public allPairs;

    event PairCreated(address indexed token0, address indexed token1, address pair, uint256);

    function createPair(address tokenA, address tokenB) external returns (address pair) {
        (address token0, address token1) = tokenA < tokenB ? (tokenA, tokenB) : (tokenB, tokenA);
        pair = address(new MockPair(token0, token1));
        allPairs.push(pair);
        emit PairCreated(token0, token1, pair, allPairs.length);
    }
}
