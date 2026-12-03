import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

// Deploys the registry. The deploying account becomes the operator (the port authority).
// Local:   npx hardhat ignition deploy ignition/modules/ShipmentRegistry.ts
// Week 8 deploys the same module to Sepolia.
export default buildModule("ShipmentRegistryModule", (m) => {
  const registry = m.contract("ShipmentRegistry");
  return { registry };
});
