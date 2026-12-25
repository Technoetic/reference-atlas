// Words shown for the coded fields, shared by the app and the static pages.
import words from './words.mjs';

export const KINDS = words.kinds;
export const STATUSES = words.statuses;
export const REASONS = words.reasons;

export const kindLabel = kind => KINDS[kind]?.label ?? '출처';
export const kindCaption = kind => KINDS[kind]?.caption ?? 'SOURCE';
export const statusLabel = status => STATUSES[status]?.label ?? '참조';
export const reasonText = reason => REASONS[reason] ?? '문서에 주소만 나옵니다.';
export const yearNote = source => (source.year == null ? '' : words.years[source.yearBasis] ?? '');
