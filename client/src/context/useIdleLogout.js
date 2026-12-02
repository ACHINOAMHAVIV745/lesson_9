import { useEffect, useRef } from 'react'
import { IDLE_TIMEOUT_MS } from '../config.js'

const ACTIVITY_EVENTS = ['mousemove', 'mousedown', 'keydown', 'wheel', 'touchstart', 'scroll']

// קורא ל-onIdle אחרי IDLE_TIMEOUT_MS בלי פעילות. פעיל רק כש-enabled=true (משתמש מחובר).
// הבדיקה משווה חותמות זמן ולא סופרת עם setTimeout, כך שהיא נכונה גם אחרי שינה של המחשב
// או טאב ברקע שבו הדפדפן מאט טיימרים.
export function useIdleLogout(enabled, onIdle) {
  const onIdleRef = useRef(onIdle)

  useEffect(() => {
    onIdleRef.current = onIdle
  })

  useEffect(() => {
    if (!enabled) return undefined

    let lastActivity = Date.now()
    let fired = false

    const markActive = () => {
      lastActivity = Date.now()
    }
    // capture: גם גלילה בתוך אלמנטים (אירוע scroll לא עולה למעלה) נספרת כפעילות
    const options = { passive: true, capture: true }
    ACTIVITY_EVENTS.forEach((name) => window.addEventListener(name, markActive, options))

    const interval = setInterval(() => {
      if (!fired && Date.now() - lastActivity >= IDLE_TIMEOUT_MS) {
        fired = true
        onIdleRef.current()
      }
    }, 1000)

    return () => {
      clearInterval(interval)
      ACTIVITY_EVENTS.forEach((name) => window.removeEventListener(name, markActive, options))
    }
  }, [enabled])
}
