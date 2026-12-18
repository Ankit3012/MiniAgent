import { useCallback, useEffect, useState } from 'react';

// Loads data when a page opens. `load` must be a stable function.
export function useLoad(load) {
  const [state, setState] = useState({ data: null, error: '' });
  const reload = useCallback(
    () =>
      load().then(
        (data) => setState({ data, error: '' }),
        (error) => setState({ data: null, error: error.message }),
      ),
    [load],
  );
  useEffect(() => {
    reload();
  }, [reload]);
  return { ...state, reload };
}
