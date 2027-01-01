import AxeBuilder from '@axe-core/playwright';
import { type Page, expect } from '@playwright/test';

export type KnownAccessibilityExclusion = {
  ruleId: string;
  selector?: string;
  reason: string;
  todo: string;
};

/**
 * Central registry for documented WCAG 2.2 AA axe-core exclusions that cannot
 * be resolved immediately inside `frontend/kesaseteli/handler/src` (for example,
 * upstream HDS internals or shared components outside Handler scope).
 *
 * Every entry MUST explain why the exclusion exists and include a follow-up TODO.
 */
export const KNOWN_ACCESSIBILITY_EXCLUSIONS: readonly KnownAccessibilityExclusion[] =
  [
    {
      ruleId: 'label-content-name-mismatch',
      selector: 'Table-module_sortButton',
      reason:
        'Upstream hds-react@6.0.5 Table sets aria-label="Järjestetty laskevaan järjestykseen" on sort buttons without including the visible column label text.',
      todo: 'Remove once hds-react fixes Table sort button accessible names (or after upgrading hds-react).',
    },
  ];

export const WCAG_22_AA_TAGS: readonly string[] = [
  'wcag2a',
  'wcag2aa',
  'wcag21a',
  'wcag21aa',
  'wcag22aa',
];

const matchesKnownExclusion = (
  ruleId: string,
  nodeTargets: string[],
  exclusions: readonly KnownAccessibilityExclusion[] = KNOWN_ACCESSIBILITY_EXCLUSIONS
): boolean =>
  exclusions.some((exclusion) => {
    if (exclusion.ruleId !== ruleId) {
      return false;
    }
    const { selector } = exclusion;
    if (!selector) {
      return true;
    }
    return nodeTargets.some((target) => target.includes(selector));
  });

/**
 * Runs axe-core WCAG 2.2 AA scanning against the current page state and fails
 * on any violation not explicitly listed in `KNOWN_ACCESSIBILITY_EXCLUSIONS`.
 */
export const expectNoWcagViolations = async (
  page: Page,
  contextDescription: string
): Promise<void> => {
  // Legacy mode keeps axe in-page instead of opening a blank tab via
  // context.newPage() in finishRun(), avoiding white-page flashes in recordings.
  // Safe here because these views do not embed cross-origin iframes.
  const results = await new AxeBuilder({ page })
    .setLegacyMode(true)
    .withTags([...WCAG_22_AA_TAGS])
    .analyze();

  const unexpectedViolations = results.violations
    .map((violation) => {
      const remainingNodes = violation.nodes.filter((node) => {
        const targets = node.target.map(String);
        return !matchesKnownExclusion(violation.id, targets);
      });
      return {
        ...violation,
        nodes: remainingNodes,
      };
    })
    .filter((violation) => violation.nodes.length > 0);

  const formattedSummary = unexpectedViolations
    .map((violation) => {
      const targets = violation.nodes
        .map(
          (node) =>
            `    - ${node.target.join(' ')} (${
              node.failureSummary?.replace(/\n/g, ' ') ?? ''
            })`
        )
        .join('\n');
      return `[${violation.impact ?? 'unknown'}] ${violation.id}: ${
        violation.help
      } (${violation.helpUrl})\n${targets}`;
    })
    .join('\n\n');

  expect(
    unexpectedViolations,
    `WCAG 2.2 AA violations detected on "${contextDescription}":\n\n${formattedSummary}`
  ).toEqual([]);
};
