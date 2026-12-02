// ההרשאות כאן משקפות את מה ש-server/main.py מאפשר, והן משמשות להצגת הממשק בלבד.
// השרת הוא זה שאוכף: גם אם כפתור מוצג בטעות, השרת יחזיר 403.
//
//   admin     - הכול
//   secretary - קריאה בלבד (כל כתיבה מחזירה 403)
//   user      - קורא ועורך רק נתונים שהוא הבעלים שלהם

export const ROLES = {
  admin: 'admin',
  secretary: 'secretary',
  user: 'user',
}

export const ROLE_LABELS = {
  admin: 'מנהל',
  secretary: 'מזכיר',
  user: 'משתמש',
}

// מסך המשתמשים: משתמש רגיל היה רואה בו רק את עצמו, ולכן הוא למנהל ולמזכיר בלבד
export const USERS_PAGE_ROLES = [ROLES.admin, ROLES.secretary]

export function isAdmin(user) {
  return user?.role === ROLES.admin
}

// require_write בשרת: כל תפקיד חוץ ממזכיר
export function canWrite(user) {
  return !!user && user.role !== ROLES.secretary
}

// require_write + check_access בשרת: מנהל על הכול, משתמש רק על משימה שלו
export function canModifyTask(user, task) {
  return canWrite(user) && (isAdmin(user) || task.user_id === user.id)
}

// require_admin בשרת: יצירה ומחיקה של משתמשים ושינוי תפקיד
export function canManageUsers(user) {
  return isAdmin(user)
}
