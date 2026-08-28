// src/lib/validation.ts
// Zod schemas for all forms

import { z } from 'zod';

export const farmerFormSchema = z.object({
  commodity: z.string().min(1, 'Please select a commodity'),
  quantity_kg: z
    .number({ message: 'Enter a valid number' })
    .positive('Quantity must be greater than 0')
    .max(100_000, 'Quantity too large'),
  input_mode: z.enum(['coordinates', 'district']),
  latitude: z.number().min(-90).max(90).optional(),
  longitude: z.number().min(-180).max(180).optional(),
  district: z.string().optional(),
  max_markets: z.number().int().min(3).max(5).optional().default(5),
}).superRefine((val, ctx) => {
  if (val.input_mode === 'coordinates') {
    if (val.latitude === undefined || val.latitude === null) {
      ctx.addIssue({ code: 'custom', path: ['latitude'], message: 'Latitude is required' });
    }
    if (val.longitude === undefined || val.longitude === null) {
      ctx.addIssue({ code: 'custom', path: ['longitude'], message: 'Longitude is required' });
    }
  } else {
    if (!val.district?.trim()) {
      ctx.addIssue({ code: 'custom', path: ['district'], message: 'District is required' });
    }
  }
});

export type FarmerFormValues = z.infer<typeof farmerFormSchema>;
