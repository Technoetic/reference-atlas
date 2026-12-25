// Everything about the six citing repositories lives in repositories.mjs, which
// the Python tools read too. Adding a seventh means adding one entry there.
import repositories from './repositories.mjs';

export { repositories };
export const OWNER = 'Technoetic';
export const PLUGINS = Object.fromEntries(repositories.map(({ id, label, css }) => [id, { label, css }]));

const byID = new Map(repositories.map(row => [row.id, row]));
const former = new Map(repositories.flatMap(row => row.former.map(name => [name, row.id])));

// Public GitHub repository name for a plugin id.
export const repository = plugin => byID.get(plugin)?.slug ?? plugin;
export const repositoryURL = plugin => `https://github.com/${OWNER}/${repository(plugin)}`;

// Only citing repositories are normalized here. External works (including
// GS1/EPCIS) keep their own identity in the source registry.
export const canonicalPlugin = value => former.get(value) ?? value;
