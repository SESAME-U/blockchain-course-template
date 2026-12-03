import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

// Deploys TradeToken. The deploying account owns it and receives the initial 100,000 TTT.
// Local:    npx hardhat ignition deploy ignition/modules/TradeToken.ts
// Sepolia:  npx hardhat ignition deploy ignition/modules/TradeToken.ts --network sepolia
export default buildModule("TradeTokenModule", (m) => {
  const token = m.contract("TradeToken");
  return { token };
});
