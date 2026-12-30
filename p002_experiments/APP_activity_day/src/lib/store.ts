import type { AppSnapshot } from '../types'
import { snapshotForBridge } from './engine'

const DB_NAME = 'bgi-activity-day-prototype'
const STORE_NAME = 'snapshots'
const SNAPSHOT_KEY = 'current'
const FALLBACK_KEY = 'bgi-activity-day-fallback'

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, 1)
    request.onupgradeneeded = () => {
      if (!request.result.objectStoreNames.contains(STORE_NAME)) request.result.createObjectStore(STORE_NAME)
    }
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error)
  })
}

export async function loadSnapshot(): Promise<AppSnapshot | null> {
  try {
    const db = await openDb()
    return await new Promise((resolve, reject) => {
      const request = db.transaction(STORE_NAME, 'readonly').objectStore(STORE_NAME).get(SNAPSHOT_KEY)
      request.onsuccess = () => { db.close(); resolve((request.result as AppSnapshot | undefined) ?? null) }
      request.onerror = () => { db.close(); reject(request.error) }
    })
  } catch {
    const value = localStorage.getItem(FALLBACK_KEY)
    return value ? JSON.parse(value) as AppSnapshot : null
  }
}

export async function saveSnapshot(snapshot: AppSnapshot): Promise<void> {
  try {
    const db = await openDb()
    await new Promise<void>((resolve, reject) => {
      const transaction = db.transaction(STORE_NAME, 'readwrite')
      transaction.objectStore(STORE_NAME).put(snapshot, SNAPSHOT_KEY)
      transaction.oncomplete = () => resolve()
      transaction.onerror = () => reject(transaction.error)
    })
    db.close()
  } catch {
    localStorage.setItem(FALLBACK_KEY, JSON.stringify(snapshot))
  }
}

export async function clearSnapshot(): Promise<void> {
  localStorage.removeItem(FALLBACK_KEY)
  try {
    const db = await openDb()
    await db.transaction(STORE_NAME, 'readwrite').objectStore(STORE_NAME).delete(SNAPSHOT_KEY)
    db.close()
  } catch { /* fallback already cleared */ }
}

export function installBridge(getSnapshot: () => AppSnapshot) {
  window.ActivityDayBridge = {
    schemaVersion: 'activity-day-v1',
    getSnapshot: () => snapshotForBridge(getSnapshot()),
    exportJson: () => JSON.stringify(snapshotForBridge(getSnapshot()), null, 2),
  }
}

declare global {
  interface Window {
    ActivityDayBridge?: {
      schemaVersion: 'activity-day-v1'
      getSnapshot: () => AppSnapshot
      exportJson: () => string
    }
  }
}
