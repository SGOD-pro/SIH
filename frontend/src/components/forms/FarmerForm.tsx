// src/components/forms/FarmerForm.tsx
import { useEffect, useState } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Search, Crosshair, MapPin } from 'lucide-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { farmerFormSchema, type FarmerFormValues } from '@/lib/validation';
import { useCommodities } from '@/hooks/useCommodities';
import type { RecommendationRequest } from '@/types/api';

interface FarmerFormProps {
  onSubmit: (req: RecommendationRequest) => void;
  isLoading: boolean;
  activeRequest?: RecommendationRequest | null;
}

export function FarmerForm({ onSubmit, isLoading, activeRequest }: FarmerFormProps) {
  const { commodities, loading: commoditiesLoading } = useCommodities();
  const [locatingGPS, setLocatingGPS] = useState(false);

  const form = useForm<FarmerFormValues>({
    resolver: zodResolver(farmerFormSchema),
    defaultValues: {
      commodity: '',
      quantity_kg: undefined,
      input_mode: 'coordinates',
      max_markets: 5,
    },
  });

  // Keep form in sync when restoring from history or resetting
  useEffect(() => {
    if (activeRequest) {
      form.reset({
        commodity: activeRequest.commodity,
        quantity_kg: activeRequest.quantity_kg,
        input_mode: activeRequest.location ? 'coordinates' : 'district',
        latitude: activeRequest.location?.latitude,
        longitude: activeRequest.location?.longitude,
        district: activeRequest.district ?? '',
        max_markets: activeRequest.max_markets ?? 5,
      });
    } else {
      form.reset({
        commodity: '',
        quantity_kg: undefined,
        input_mode: 'coordinates',
        latitude: undefined,
        longitude: undefined,
        district: '',
        max_markets: 5,
      });
    }
  }, [activeRequest, form]);

  const inputMode = form.watch('input_mode');

  const handleGPS = () => {
    if (!navigator.geolocation) {
      toast.error('Geolocation is not supported by your browser.');
      return;
    }
    setLocatingGPS(true);
    navigator.geolocation.getCurrentPosition(
      pos => {
        form.setValue('input_mode', 'coordinates');
        form.setValue('latitude', parseFloat(pos.coords.latitude.toFixed(4)));
        form.setValue('longitude', parseFloat(pos.coords.longitude.toFixed(4)));
        setLocatingGPS(false);
        toast.success(`Location set: ${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`);
      },
      () => {
        setLocatingGPS(false);
        toast.error('Could not get GPS location. Switched to district mode, or enter coordinates (e.g. Bhubaneswar: 20.2961, 85.8245).');
        form.setValue('input_mode', 'district');
      },
    );
  };

  const handleSubmit = form.handleSubmit(
    values => {
      const req: RecommendationRequest = {
        commodity: values.commodity,
        quantity_kg: values.quantity_kg,
        max_markets: values.max_markets,
        ...(values.input_mode === 'coordinates'
          ? { location: { latitude: values.latitude!, longitude: values.longitude! } }
          : { district: values.district }),
      };
      onSubmit(req);
    },
    errors => {
      console.warn('Form validation failed:', Object.keys(errors));
    },
  );

  return (
    <form
      noValidate
      onSubmit={handleSubmit}
      className="bg-card rounded-[20px] border border-border p-6 md:p-8 card-shadow transition-colors duration-200"
      id="farmer-form"
      aria-label="Find best market"
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Commodity */}
        <div className="space-y-1.5">
          <Label htmlFor="commodity-select" className="text-sm font-medium text-foreground">
            Crop / Commodity <span className="text-destructive">*</span>
          </Label>
          {commoditiesLoading ? (
            <Skeleton className="h-[52px] rounded-[8px]" />
          ) : (
            <Controller
              name="commodity"
              control={form.control}
              render={({ field }) => (
                <Select value={field.value} onValueChange={field.onChange}>
                  <SelectTrigger
                    id="commodity-select"
                    className="w-full h-[52px] rounded-[8px] border-input bg-card text-foreground focus:ring-2 focus:ring-primary focus:border-primary text-base"
                  >
                    <SelectValue placeholder="Select commodity…" />
                  </SelectTrigger>
                  <SelectContent>
                    {commodities.map(c => (
                      <SelectItem key={c.id} value={c.name} className="py-2.5 px-3 cursor-pointer flex items-center justify-between">
                        <span className="font-medium text-foreground">{c.name}</span>
                        <span className="text-[11px] font-medium text-muted-foreground bg-muted border border-border/60 px-2 py-0.5 rounded-full ml-2">
                          {c.perishability === 'PERISHABLE' ? 'Perishable' :
                           c.perishability === 'SEMI_DURABLE' ? 'Semi-durable' : 'Durable'}
                        </span>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            />
          )}
          {form.formState.errors.commodity && (
            <p className="text-xs text-destructive mt-1">{form.formState.errors.commodity.message}</p>
          )}
        </div>

        {/* Quantity */}
        <div className="space-y-1.5">
          <Label htmlFor="quantity-input" className="text-sm font-medium text-foreground">
            Quantity <span className="text-muted-foreground font-normal">(kg)</span> <span className="text-destructive">*</span>
          </Label>
          <Input
            id="quantity-input"
            type="number"
            min={1}
            max={100000}
            step={10}
            placeholder="e.g. 500"
            className="h-[52px] rounded-[8px] border-input bg-card text-foreground focus:ring-2 focus:ring-primary text-base"
            {...form.register('quantity_kg', { valueAsNumber: true })}
          />
          {form.formState.errors.quantity_kg && (
            <p className="text-xs text-destructive mt-1">{form.formState.errors.quantity_kg.message}</p>
          )}
        </div>
      </div>

      {/* Demo data coverage disclaimer */}
      <p className="text-xs text-muted-foreground mt-3">
        Demo dataset coverage: Odisha mandis (Bhubaneswar, Cuttack, Puri, Berhampur, Sambalpur). Expanding in Phase 1.
      </p>

      {/* Location mode toggle */}
      <div className="mt-5 space-y-1.5">
        <Label className="text-sm font-medium text-foreground">Your Location</Label>
        <div className="flex rounded-[8px] border border-border overflow-hidden w-fit">
          {(['coordinates', 'district'] as const).map(mode => (
            <button
              key={mode}
              type="button"
              onClick={() => form.setValue('input_mode', mode)}
              className={`px-4 py-2 text-sm font-medium transition-colors ${
                inputMode === mode
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-card text-muted-foreground hover:bg-muted'
              }`}
            >
              {mode === 'coordinates' ? 'GPS / Coordinates' : 'District Name'}
            </button>
          ))}
        </div>
      </div>

      {/* Location inputs */}
      {inputMode === 'coordinates' ? (
        <div className="mt-4 space-y-2">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="lat-input" className="text-xs text-muted-foreground">Latitude</Label>
              <Input
                id="lat-input"
                type="number"
                step="0.0001"
                placeholder="20.2961"
                className="h-[52px] rounded-[8px] border-input bg-card text-foreground focus:ring-2 focus:ring-primary text-base"
                {...form.register('latitude', { valueAsNumber: true })}
              />
              {form.formState.errors.latitude && (
                <p className="text-xs text-destructive">{form.formState.errors.latitude.message}</p>
              )}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="lon-input" className="text-xs text-muted-foreground">Longitude</Label>
              <Input
                id="lon-input"
                type="number"
                step="0.0001"
                placeholder="85.8245"
                className="h-[52px] rounded-[8px] border-input bg-card text-foreground focus:ring-2 focus:ring-primary text-base"
                {...form.register('longitude', { valueAsNumber: true })}
              />
              {form.formState.errors.longitude && (
                <p className="text-xs text-destructive">{form.formState.errors.longitude.message}</p>
              )}
            </div>
            <div className="flex flex-col justify-end">
              <Button
                type="button"
                variant="outline"
                className="h-[52px] rounded-[8px] border-input bg-card text-foreground hover:border-primary hover:text-primary transition-colors"
                onClick={handleGPS}
                disabled={locatingGPS}
                id="gps-button"
              >
                <Crosshair className="w-4 h-4 mr-2" />
                {locatingGPS ? 'Locating…' : 'Use GPS'}
              </Button>
            </div>
          </div>
          <p className="text-xs text-muted-foreground">Try: Bhubaneswar — 20.2961, 85.8245</p>
        </div>
      ) : (
        <div className="mt-4 space-y-1.5">
          <Label htmlFor="district-input" className="text-xs text-muted-foreground">District Name</Label>
          <div className="relative">
            <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              id="district-input"
              type="text"
              placeholder="e.g. Khordha, Cuttack, Puri, Ganjam, Sambalpur…"
              className="h-[52px] pl-9 rounded-[8px] border-input bg-card text-foreground focus:ring-2 focus:ring-primary text-base"
              {...form.register('district')}
            />
          </div>
          {form.formState.errors.district && (
            <p className="text-xs text-destructive">{form.formState.errors.district.message}</p>
          )}
          <p className="text-xs text-muted-foreground">Supported demo districts: Khordha, Cuttack, Puri, Ganjam, Sambalpur</p>
        </div>
      )}

      {/* Submit */}
      <div className="mt-6 flex items-center gap-3">
        <Button
          type="submit"
          disabled={isLoading}
          id="find-market-button"
          className="h-[48px] px-8 bg-primary hover:bg-primary/90 text-primary-foreground rounded-[8px] text-base font-medium transition-all duration-200 hover:shadow-md active:scale-[0.98]"
        >
          {isLoading ? (
            <span className="flex items-center gap-2">
              <span className="w-4 h-4 border-2 border-primary-foreground/40 border-t-primary-foreground rounded-full animate-spin" />
              Finding best market…
            </span>
          ) : (
            <span className="flex items-center gap-2">
              <Search className="w-4 h-4" />
              Find Best Market
            </span>
          )}
        </Button>
        <p className="text-xs text-muted-foreground">Analysing {form.watch('max_markets') ?? 5} nearest mandis</p>
      </div>
    </form>
  );
}
