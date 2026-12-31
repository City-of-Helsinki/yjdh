import type JobType from 'kesaseteli-shared/types/job-type';

import { DEFAULT_JOB_TYPES } from '../data/jobTypes';

export const createJobTypes = (): JobType[] =>
  DEFAULT_JOB_TYPES.map((jobType) => ({ ...jobType }));
