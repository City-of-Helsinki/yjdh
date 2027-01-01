/**
 * First/last name combinations recognized by Django's mock VTJ service when
 * `NEXT_PUBLIC_MOCK_FLAG=True` (and mirrored by our mocked Playwright API).
 */
export const VTJ_MOCK_PROFILES = {
  livesInHelsinki: {
    first_name: 'VTJ-testi',
    last_name: 'Kotikunta Helsinki',
  },
  livesOutsideHelsinki: {
    first_name: 'VTJ-testi',
    last_name: 'Kotikunta Utsjoki',
  },
  isDead: {
    first_name: 'VTJ-testi',
    last_name: 'Kuollut',
  },
  vtjNotFound: {
    first_name: 'VTJ-testi',
    last_name: 'Ei löydy',
  },
  vtjTimeout: {
    first_name: 'VTJ-testi',
    last_name: 'Ei vastaa',
  },
  vtjDifferentLastName: {
    first_name: 'VTJ-testi',
    last_name: 'Väärä sukunimi',
  },
} as const;
