export const PLUGINS = {
  'agentic-vault': { label: 'Agentic Vault', css: 'av' },
  'semantic-crosscheck': { label: 'Semantic Crosscheck', css: 'sc' },
  'node-pg-defense': { label: 'Node PG Defense', css: 'npd' },
  'decision-router': { label: 'Decision Router', css: 'avdr' },
  'epcis': { label: 'EPCIS & CBV', css: 'pgt' },
  'bqa': { label: 'BarcodeQA', css: 'bqa' },
};

// Public GitHub repository slug for a plugin whose repository was renamed.
export const REPOSITORIES = { epcis: 'epcis-cbv' };
export function repository(plugin) {
  return REPOSITORIES[plugin] ?? plugin;
}

// Only normalize collection identifiers. External works (including GS1/EPCIS)
// retain their own repository identity in the source registry.
export function canonicalPlugin(value) {
  if (
    value === 'agentic-vault-prompt-router'
    || value === 'agentic vault prompt router'
    || value === 'agentic-vault-decision-router'
    || value === 'agentic vault decision router'
  ) return 'decision-router';
  if (value === 'pg-traceability' || value === 'pg traceability' || value === 'EPCIS') return 'epcis';
  if (value === 'epcis-cbv' || value === 'epcis & cbv') return 'epcis';
  if (['BarcodeQA', 'barcodeqa', 'mes-barcode-bqa', 'mes barcode bqa', 'barcode-bqa', 'barcode bqa'].includes(value)) return 'bqa';
  return value;
}
