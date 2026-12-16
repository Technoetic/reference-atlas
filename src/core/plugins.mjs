export const PLUGINS = {
  'agentic-vault': { label: 'Agentic Vault', css: 'av' },
  'semantic-crosscheck': { label: 'Semantic Crosscheck', css: 'sc' },
  'node-pg-defense': { label: 'Node PG Defense', css: 'npd' },
  'agentic-vault-decision-router': { label: 'Agentic Vault Decision Router', css: 'avdr' },
  'epcis': { label: 'EPCIS', css: 'pgt' },
};

// Only normalize collection identifiers. External works (including GS1/EPCIS)
// retain their own repository identity in the source registry.
export function canonicalPlugin(value) {
  if (value === 'agentic-vault-prompt-router') return 'agentic-vault-decision-router';
  if (value === 'pg-traceability' || value === 'pg traceability' || value === 'EPCIS') return 'epcis';
  return value;
}
