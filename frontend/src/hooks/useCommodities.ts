// src/hooks/useCommodities.ts
import { useState, useEffect } from 'react';
import { getCommodities } from '@/services/api';
import type { CommodityOut } from '@/types/api';

export function useCommodities() {
  const [commodities, setCommodities] = useState<CommodityOut[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCommodities()
      .then(res => setCommodities(res.data))
      .catch(() => {
        // Fallback to common commodities so form is usable even if API is down
        setCommodities([
          { id: 'tomato', name: 'Tomato', perishability: 'PERISHABLE' },
          { id: 'onion', name: 'Onion', perishability: 'SEMI_DURABLE' },
          { id: 'wheat', name: 'Wheat', perishability: 'DURABLE' },
        ]);
      })
      .finally(() => setLoading(false));
  }, []);

  return { commodities, loading };
}
