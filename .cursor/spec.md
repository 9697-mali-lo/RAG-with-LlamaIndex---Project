1. System Architecture (ארכיטקטורת מערכת)
פירוט הקשר בין הרכיבים.

Pattern: Client-Side Rendering (CSR) באמצעות Vite.

API Layer: שימוש ב-Axios כ-Singleton עם Interceptors לניהול JWT.

Routing: React Router DOM עם הגדרת PrivateRoutes מבוססי תפקידים (RBAC).

2. Tech Stack Definition (הגדרת סטאק טכנולוגי)
כדי שה-AI לא יציע ספריות לא רלוונטיות.

Framework: React 19.2.0 (Strict Mode).

Styling: Material-UI (MUI) v6. התאמה אישית דרך createTheme.

State Management: React Context API (Auth, Ticket, UI).

Validation: שימוש ב-Zod או Formik/React Hook Form (לציין אם הוחלט).

3. Data Models & Types (מודלים של נתונים)
הגדרת הישויות המרכזיות (מתוך ה-Roadmap).

User: id, email, role (USER|SUPPORT|ADMIN), profile.

Ticket: id, title, description, status (OPEN|IN_PROGRESS|RESOLVED|CLOSED), priority (LOW|MEDIUM|HIGH|CRITICAL), assignee_id, created_at.

4. Component Hierarchy (היררכיית רכיבים)
פירוט מבנה התיקיות כפי שהוגדר ב-Windsurf:

src/api: ניהול קריאות HTTP.

src/components/common: כפתורים, אינפוטים ומודלים גנריים של MUI.

src/context: ספקי ה-State הגלובליים.

src/hooks: לוגיקה ניתנת לשימוש חוזר (למשל useAuth, useTickets).

5. Technical Rules (חוקים טכניים לעבודה)
הנחיות קריטיות ל-AI:

TypeScript: חובה להשתמש ב-Interfaces עבור כל ה-Props וה-API Responses. אין להשתמש ב-any.

Styling: אין להשתמש ב-CSS Files. כל העיצוב חייב להתבצע דרך ה-sx prop של MUI או styled components.

RTL Support: המערכת תומכת בעברית, יש לוודא שימוש ב-RTL plugin של MUI.