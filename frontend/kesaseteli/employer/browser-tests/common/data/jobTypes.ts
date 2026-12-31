import type JobType from 'kesaseteli-shared/types/job-type';

export const DEFAULT_JOB_TYPES: readonly JobType[] = [
  { id: 'sports_and_leisure', name: 'Liikunta ja vapaa-aika' },
  { id: 'restaurant_and_cafe', name: 'Ravintola- ja kahvila-ala' },
  { id: 'retail', name: 'Kaupan ala' },
  { id: 'office_and_media', name: 'Toimisto- ja mediatyö' },
  { id: 'other', name: 'Muu' },
];
