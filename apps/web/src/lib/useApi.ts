import { useCallback, useEffect, useState } from 'react'

import { api } from './api'

/** Load JSON from the API. `reload()` fetches again. */
export function useApi<T>(path: string) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      setData(await api<T>(path))
      setError(null)
    } catch (e) {
      setError(String(e))
    } finally {
      setLoading(false)
    }
  }, [path])

  useEffect(() => {
    setData(null) // a new path: show the loader, not the old page's data
    void reload()
  }, [reload])

  return { data, error, loading, reload }
}
