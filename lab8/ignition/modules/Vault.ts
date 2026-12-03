import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

// Deploys the fixed Vault. The deploying account becomes its owner.
// Local:    npx hardhat ignition deploy ignition/modules/Vault.ts
// Sepolia:  npx hardhat ignition deploy ignition/modules/Vault.ts --network sepolia
export default buildModule("VaultModule", (m) => {
  const vault = m.contract("Vault");
  return { vault };
});
