# GHMS Frontend - Project Context & Architecture

**Last Updated:** April 6, 2026  
**Project:** Guest House Management System (GHMS)  
**Status:** Feature-complete frontend with no external API integration yet

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Technology Stack](#technology-stack)
3. [Directory Structure](#directory-structure)
4. [Routing Configuration](#routing-configuration)
5. [Component Architecture](#component-architecture)
6. [State Management & Context](#state-management--context)
7. [Type Definitions](#type-definitions)
8. [Mock Data Structure](#mock-data-structure)
9. [API Endpoints Specification](#api-endpoints-specification)
10. [Development Setup](#development-setup)

---

## Project Overview

**GHMS** is a role-based guest house management platform designed for managing multiple property locations, bookings, room allocations, and maintenance operations.

### Key Features
- ✅ Role-based authentication (Admin & Manager roles)
- ✅ Multi-property management with room-level granularity
- ✅ Guest booking system with approval workflow
- ✅ Real-time room occupancy tracking
- ✅ Maintenance ticket management
- ✅ Analytics & reporting dashboard
- ✅ Auto-expiring pending bookings (countdown system)
- ✅ Visual room layout builder
- ✅ Toast notifications & responsive UI

### Users & Roles
| Role | Responsibilities | Access |
|------|------------------|--------|
| **Admin** | System management, approvals, settings | All admin routes, system configuration |
| **Manager** | Daily operations, bookings, maintenance | Manager dashboard, assigned guest houses only |

---

## Technology Stack

### Core Framework
- **React 18.3.1** - UI library
- **React Router v6** - Client-side routing
- **TypeScript 5.8.3** - Type safety
- **Vite 5.4** - Build tool & dev server (port 8080)
- **Tailwind CSS 3.4** - Utility-first styling
- **shadcn/ui** - Pre-built component library (~45 components)

### State Management & Forms
- **React Context API** - Global application state
- **React Hook Form** - Form state management
- **Zod** - Schema validation
- **TanStack React Query** - Async data fetching (ready for API integration)

### UI & Styling
- **Radix UI** - Accessible component primitives
- **Lucide React** - Icon library (344+ icons)
- **Sonner** - Toast notifications
- **Recharts** - Data visualization
- **Tailwind CSS Typography** - Rich text styling
- **Embla Carousel** - Image carousel
- **React Day Picker** - Date selection

### Utilities
- **Date-fns** - Date manipulation
- **Class-variance-authority** - Component variant management
- **clsx/tailwind-merge** - CSS class utilities

### Testing & Quality
- **Vitest 3.2.4** - Unit testing
- **Testing Library** - React component testing
- **Playwright 1.57** - E2E testing
- **ESLint 9.32** - Code linting

---

## Directory Structure

```
Frontend/
├── src/
│   ├── components/
│   │   ├── ui/                          # shadcn/ui components (~45 files)
│   │   │   ├── accordion.tsx
│   │   │   ├── alert-dialog.tsx
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── dropdown-menu.tsx
│   │   │   ├── form.tsx
│   │   │   ├── input.tsx
│   │   │   ├── label.tsx
│   │   │   ├── select.tsx
│   │   │   ├── sidebar.tsx
│   │   │   ├── table.tsx
│   │   │   ├── tabs.tsx
│   │   │   ├── toast.tsx
│   │   │   ├── toaster.tsx
│   │   │   └── [40+ more UI components]
│   │   ├── AppSidebar.tsx               # Role-based navigation sidebar
│   │   ├── DashboardLayout.tsx          # Main layout wrapper (2-column)
│   │   ├── ProtectedRoute.tsx           # Route guard for role-based access
│   │   ├── Bed.tsx                      # Bed visualization
│   │   ├── RoomCard.tsx                 # Room display component
│   │   ├── SortDropdown.tsx             # Sorting utility
│   │   ├── StatCard.tsx                 # KPI display component
│   │   └── StatusBadges.tsx             # Status & category badges
│   │
│   ├── pages/
│   │   ├── Index.tsx                    # Root/home page
│   │   ├── LoginPage.tsx                # Authentication page
│   │   ├── NotFound.tsx                 # 404 error page
│   │   │
│   │   ├── admin/                       # Admin-only pages
│   │   │   ├── AdminDashboard.tsx       # Admin overview, pending approvals count
│   │   │   ├── AdminGuestHouses.tsx     # Create/edit/delete guest houses
│   │   │   ├── AdminManagers.tsx        # User management for managers
│   │   │   ├── AdminRoomLayoutBuilder.tsx  # Visual grid editor for room layouts
│   │   │   ├── AdminPendingApprovals.tsx   # Approve/reject bookings with countdown
│   │   │   ├── AdminReports.tsx         # System analytics & charts
│   │   │   └── AdminSettings.tsx        # Company config, SMTP, dosAndDonts
│   │   │
│   │   └── manager/                     # Manager-only pages
│   │       ├── ManagerDashboard.tsx     # Daily operations summary
│   │       ├── ManagerRoomGrid.tsx      # Real-time room occupancy grid
│   │       ├── ManagerNewBooking.tsx    # Create new guest bookings
│   │       ├── ManagerBookings.tsx      # Manage existing bookings
│   │       ├── ManagerMaintenance.tsx   # Maintenance ticket CRUD
│   │       └── ManagerReports.tsx       # Guest house analytics
│   │
│   ├── context/
│   │   └── AppContext.tsx               # Global state, auth, CRUD operations
│   │
│   ├── types/
│   │   └── index.ts                     # All TypeScript interfaces & types
│   │
│   ├── data/
│   │   └── mockData.ts                  # Sample data for development
│   │
│   ├── hooks/
│   │   ├── use-mobile.tsx               # Mobile responsiveness hook
│   │   └── use-toast.ts                 # Toast notification hook
│   │
│   ├── lib/
│   │   └── utils.ts                     # Utility functions (cn, etc.)
│   │
│   ├── test/
│   │   ├── example.test.ts              # Sample test file
│   │   └── setup.ts                     # Vitest setup
│   │
│   ├── App.tsx                          # Main app routing & providers
│   ├── main.tsx                         # React DOM entry point
│   ├── index.css                        # Global styles
│   ├── App.css                          # App-specific styles
│   └── vite-env.d.ts                    # Vite type definitions
│
├── public/
│   └── robots.txt                       # SEO configuration
│
├── Configuration Files
│   ├── vite.config.ts                   # Build config (port 8080, @/ alias)
│   ├── vitest.config.ts                 # Unit test config
│   ├── playwright.config.ts             # E2E test config
│   ├── tailwind.config.ts               # Tailwind theming
│   ├── postcss.config.js                # PostCSS pipeline
│   ├── tsconfig.json                    # TypeScript main config
│   ├── tsconfig.app.json                # App-specific TS config
│   ├── tsconfig.node.json               # Node TS config
│   ├── eslint.config.js                 # Linting rules
│   ├── components.json                  # shadcn/ui config
│   └── package.json                     # Dependencies & scripts
│
└── Documentation
    ├── README.md                        # Project setup guide
    └── CONTEXT.md                       # This file
```

---

## Routing Configuration

### Route Structure with Role-Based Guards

```
BrowserRouter
├── AppProvider (Context/State)
│   ├── QueryClientProvider (React Query)
│   │   ├── TooltipProvider (Radix UI)
│   │   │   ├── Toaster (Sonner)
│   │   │   └── Routes
│   │   │       ├── / → /login (redirect if not authenticated)
│   │   │       ├── /login [LoginPage]
│   │   │       │
│   │   │       ├── ADMIN ROUTES (ProtectedRoute allowedRole="admin")
│   │   │       │   ├── /admin/dashboard [AdminDashboard]
│   │   │       │   ├── /admin/guest-houses [AdminGuestHouses]
│   │   │       │   ├── /admin/managers [AdminManagers]
│   │   │       │   ├── /admin/room-layout-builder [AdminRoomLayoutBuilder]
│   │   │       │   ├── /admin/pending-approvals [AdminPendingApprovals]
│   │   │       │   ├── /admin/reports [AdminReports]
│   │   │       │   └── /admin/settings [AdminSettings]
│   │   │       │
│   │   │       ├── MANAGER ROUTES (ProtectedRoute allowedRole="manager")
│   │   │       │   ├── /manager/dashboard [ManagerDashboard]
│   │   │       │   ├── /manager/room-grid [ManagerRoomGrid]
│   │   │       │   ├── /manager/bookings [ManagerBookings]
│   │   │       │   ├── /manager/new-booking [ManagerNewBooking]
│   │   │       │   ├── /manager/maintenance [ManagerMaintenance]
│   │   │       │   └── /manager/reports [ManagerReports]
│   │   │       │
│   │   │       └── * [NotFound] (catch-all for 404s)
```

### Layout Composition
- **ProtectedRoute** wraps all authenticated routes
  - Checks `user.role` in context
  - Redirects unauthorized users back to login
  - Wraps content with `DashboardLayout`

- **DashboardLayout**
  - Sidebar component (responsive, collapses on mobile)
  - Main content area
  - Applies dark theme with custom CSS variables

### Navigation Authentication
- **Login Check**: `user?.role` must exist in AppContext
- **Token Persistence**: User stored in localStorage (`ghms_user`)
- **Auto-Recovery**: App restores previous user session on page reload

---

## Component Architecture

### Layout Components

#### `AppSidebar.tsx`
- Responsive navigation sidebar
- **Role-based menu items:**
  - Admin: Dashboard, Guest Houses, Managers, Room Layout, Pending Approvals, Reports, Settings
  - Manager: Dashboard, Room Grid, Bookings, New Booking, Maintenance, Reports
- **Guest House Selector**: Dropdown for managers to switch between assigned properties
- **Logout Functionality**: Sign out button at bottom
- **Collapsed state**: Responds to `isMobile` hook for mobile devices

#### `DashboardLayout.tsx`
- Two-column layout: Sidebar + Main content
- Sidebar styling: Dark background, indigo accents
- Custom CSS variables for theming
- Maintains sidebar visibility state

#### `ProtectedRoute.tsx`
- Receives `allowedRole` prop
- Checks authenticated user's role
- Returns component if authorized, else redirects to `/login`

### Feature Components

#### `StatCard.tsx`
- KPI display component
- Props: title, value (large text), icon, color tone, optional badge
- Used in dashboards for stat summaries

#### `StatusBadges.tsx`
Exports two badge components:
- **BookingStatusBadge**: 6 states (pending, confirmed, checked_in, completed, rejected, cancelled)
- **CategoryBadge**: Maintenance ticket categories with color coding

#### `RoomCard.tsx`
- Visual room representation
- Displays room metadata
- Interactive for viewing/editing room details

#### `Bed.tsx`
- Visual bed element
- Used in room layout builder for drag-and-drop

#### `SortDropdown.tsx`
- Sorting utility for tables/lists
- Configurable sort options
- Integrates with existing data state

### UI Components Library
Located in `src/components/ui/`, these are pre-built **shadcn/ui** components styled with Tailwind CSS:

**Form Components:** `input.tsx`, `label.tsx`, `form.tsx`, `textarea.tsx`, `select.tsx`, `checkbox.tsx`, `radio-group.tsx`, `switch.tsx`, `slider.tsx`, `input-otp.tsx`

**Display Components:** `card.tsx`, `badge.tsx`, `alert.tsx`, `avatar.tsx`, `skeleton.tsx`, `progress.tsx`, `separator.tsx`, `breadcrumb.tsx`

**Dialog Components:** `dialog.tsx`, `alert-dialog.tsx`, `drawer.tsx`, `sheet.tsx`, `popover.tsx`, `hover-card.tsx`

**Navigation:** `dropdown-menu.tsx`, `command.tsx`, `navigation-menu.tsx`, `menubar.tsx`, `sidebar.tsx`, `pagination.tsx`

**Data Display:** `table.tsx`, `accordion.tsx`, `tabs.tsx`, `collapsible.tsx`, `carousel.tsx`, `scroll-area.tsx`, `resizable.tsx`

**Utility:** `tooltip.tsx`, `toast.tsx`, `toaster.tsx`, `toggle.tsx`, `toggle-group.tsx`, `context-menu.tsx`, `calendar.tsx`, `chart.tsx`, `aspect-ratio.tsx`

---

## State Management & Context

### AppContext Architecture

Located in `src/context/AppContext.tsx`

```typescript
interface AppContextType {
  // ============ Authentication State ============
  user: AuthUser | null
  login(role: 'admin' | 'manager', email: string, password: string): boolean
  logout(): void
  
  // ============ Core Data Entities ============
  // Settings & Configuration
  settings: Settings
  updateSettings(settings: Settings): void
  
  // Manager Management
  managers: Manager[]
  addManager(manager: Manager): void
  updateManager(id: string, updates: Partial<Manager>): void
  deleteManager(id: string): void
  
  // Guest House Management
  guestHouses: GuestHouse[]
  addGuestHouse(gh: GuestHouse): void
  updateGuestHouse(id: string, updates: Partial<GuestHouse>): void
  deleteGuestHouse(id: string): void
  
  // Room Management
  rooms: Room[]
  addRoom(room: Room): void
  updateRoom(id: string, updates: Partial<Room>): void
  deleteRoom(id: string): void
  
  // RoomSection Management (room allocation)
  updateRoomSection(roomId: string, sectionId: string, updates: Partial<RoomSection>): void
  
  // Booking Management
  bookings: Booking[]
  addBooking(booking: Booking): void
  updateBooking(ref: string, updates: Partial<Booking>): void
  deleteBooking(ref: string): void
  approveBooking(ref: string): void
  rejectBooking(ref: string, reason: string): void
  checkInBooking(ref: string): void
  checkOutBooking(ref: string): void
  
  // Maintenance Management
  tickets: MaintenanceTicket[]
  addTicket(ticket: MaintenanceTicket): void
  updateTicket(id: string, updates: Partial<MaintenanceTicket>): void
  deleteTicket(id: string): void
  
  // ============ Derived State ============
  selectedGHId: string        // Currently selected guest house
  setSelectedGHId(id: string): void
  
  getManagerGHs(managerId: string): GuestHouse[]  // Filter GHs by manager
  
  // ============ Countdown/Expiration ============
  // Auto-rejection of pending bookings when pendingExpiresAt time is reached
}
```

### Data Initialization
```typescript
// Initial values from mockData.ts:
initialSettings    // Company config (checkin time, checkout time, etc.)
initialManagers    // 4 sample managers
initialGuestHouses // 3 sample properties (Raipur, Mumbai, Delhi)
initialRooms       // 30+ sample rooms
initialBookings    // ~7 sample bookings
initialTickets     // Sample maintenance records
```

### Persistence Layer
```typescript
// localStorage keys:
"ghms_user"       // Authenticated user (JSON string)
"ghms_selectedGH" // Last selected guest house ID
```

### Auto-Expiration Logic
- **Interval Timer**: Runs every 1000ms (1 second)
- **Check Logic**: For each pending booking, compares `pendingExpiresAt` with current time
- **Auto-Reject**: When expiry time is reached:
  - Booking status → "rejected"
  - Rejection reason → "Approval expired"
  - Room sections → Reset to "available"
- **Cleanup**: Removes interval on component unmount

---

## Type Definitions

Complete TypeScript schema in `src/types/index.ts`:

### User & Authentication
```typescript
type UserRole = 'admin' | 'manager'

interface AuthUser {
  role: UserRole
  userId: string
  name?: string
  email?: string
}
```

### Settings & Configuration
```typescript
interface Settings {
  companyName: string
  checkinTime: string        // e.g., "14:00"
  checkoutTime: string       // e.g., "11:00"
  cleaningBufferMinutes: number
  bookingExpiryHours: number  // e.g., 24
  smtpConfig?: {
    host: string
    port: number
    email: string
    password: string
  }
  dosAndDonts: string        // Rich text/HTML
}
```

### Manager & Organization
```typescript
interface Manager {
  id: string
  name: string
  empId: string              // Employee ID
  email: string
  phone: string
  assignedGHs: string[]      // Array of guest house IDs
  status: 'active' | 'inactive'
  password: string
}

interface GuestHouse {
  id: string
  name: string
  city: string
  address: string
  floors: number
  managerId: string          // Primary manager ID
  status: 'active' | 'inactive'
}
```

### Room & Section Management
```typescript
interface RoomSection {
  sectionId: string          // e.g., "A", "B", "C"
  label: string              // Display name
  status: 'available' | 'booked' | 'occupied' | 'pending_approval' | 'maintenance'
  
  // When booked or occupied:
  guestName?: string
  bookingRef?: string        // Reference to booking
  bedType?: 'single' | 'double' | 'twin'
}

interface Room {
  id: string
  ghId: string               // Guest house ID
  number: string             // Room number
  floor: number
  gridX: number              // Layout position X
  gridY: number              // Layout position Y
  bhkCount: number           // 1 = single, 2 = double, 3 = triple room
  amenities: string[]        // e.g., ["WiFi", "AC", "TV", "Kitchenette"]
  sections: RoomSection[]    // Room can be divided into sections (A, B, C, etc.)
}
```

### Booking & Guests
```typescript
interface BookingGuest {
  name: string
  phone: string
  company: string
  type: 'employee' | 'visitor'
  empId?: string             // For employees
  gender: 'male' | 'female' | 'other'
  email: string
  
  // Allocation
  allocatedRoom: string      // Room ID
  allocatedSection: string   // Section ID within room
  
  // Travel
  pickup?: {
    location: string
    date: string
    time: string
  }
  drop?: {
    location: string
    date: string
    time: string
  }
}

interface Booking {
  ref: string                // Unique booking reference
  ghId: string               // Guest house
  
  // Guest information
  guests: BookingGuest[]     // Multiple guests per booking
  
  // Dates
  checkin: string            // ISO date
  checkout: string           // ISO date
  nights: number
  
  // Status flow
  status: 'pending' | 'confirmed' | 'checked_in' | 'completed' | 'rejected' | 'cancelled'
  actualCheckin?: string
  actualCheckout?: string
  
  // Approval workflow
  pendingExpiresAt?: number  // Timestamp for auto-rejection
  rejectionReason?: string
  
  // Additional details
  purpose: string            // e.g., "Project Work", "Family Visit"
  occupancyType: 'corporate' | 'personal' | 'other'
  pickup: boolean
  drop: boolean
  emailSent: boolean
}
```

### Maintenance Tickets
```typescript
interface MaintenanceTicket {
  id: string
  ghId: string               // Guest house
  roomId: string             // Associated room
  sectionId: string          // Specific section
  floor: number
  
  // Ticket details
  category: 'Plumbing' | 'Electrical' | 'Furniture' | 'Appliances' | 'Cleaning' | 'Other'
  priority: 'Low' | 'Medium' | 'High'
  description: string
  
  // Lifecycle
  status: 'open' | 'in_progress' | 'resolved'
  reportedAt: string         // ISO datetime
  resolvedAt?: string
  
  // SLA tracking
  resolutionHours?: number   // Time taken to resolve
  resolutionNote?: string
}
```

---

## Mock Data Structure

### Sample Company Configuration
```typescript
companyName: "Bharat Infra Corp"
checkinTime: "14:00"
checkoutTime: "11:00"
cleaningBufferMinutes: 30
bookingExpiryHours: 24
```

### Test Credentials
```
Admin Login:
  Email: admin@company.com
  Password: admin123

Manager Logins:
  Email: rajesh@bharatinfra.com     (Assigned to Raipur)
  Email: sneha@bharatinfra.com      (Assigned to Mumbai)
  Email: arvind@bharatinfra.com     (Assigned to Delhi)
  Password: pass123 (all managers)

Unassigned:
  Email: vikram@bharatinfra.com     (No guest houses)
  Password: pass123
```

### Sample Properties
| Name | City | Floors | Rooms | Manager |
|------|------|--------|-------|---------|
| Raipur Guest House | Raipur | 3 | 18 | Rajesh Kumar |
| Mumbai Guest House | Mumbai | 4 | 10 | Sneha Patel |
| Delhi Guest House | Delhi | 2 | 10 | Arvind Singh |

### Room Distribution by Property

**Raipur (18 rooms across 3 floors)**
- 1 BHK: 6 rooms
- 2 BHK: 8 rooms
- 3 BHK: 4 rooms
- Amenities mix: WiFi, AC, TV, Kitchenette (various combinations)

**Mumbai (10 rooms across 4 floors)**
- Mostly 2 BHK configurations
- Premium amenities: WiFi, AC, TV, Gym access

**Delhi (10 rooms across 2 floors)**
- Mix of 1 BHK and 2 BHK
- Standard amenities

### Sample Bookings
~7 bookings with various statuses:
- Pending (active countdown)
- Confirmed
- Checked-in
- Completed
- Rejected
- Cancelled

---

## API Endpoints Specification

### Current Status
🚨 **No external API integration implemented yet**  
All operations are in-memory with localStorage persistence

### Required Endpoints for Backend Integration

#### Authentication Endpoints
```
POST /api/auth/login
  Request:  { email: string, password: string }
  Response: { token: string, user: { id, role, name, email } }

POST /api/auth/logout
  Request:  { token: string }
  Response: { success: boolean }

GET /api/auth/verify
  Headers:  Authorization: Bearer {token}
  Response: { user: { id, role, name, email }, valid: boolean }
```

#### Settings Management
```
GET /api/admin/settings
  Response: Settings object

PUT /api/admin/settings
  Request:  Partial<Settings>
  Response: Settings object
```

#### Manager Management
```
GET /api/admin/managers
  Response: Manager[]

POST /api/admin/managers
  Request:  Manager (without id)
  Response: Manager (with generated id)

GET /api/admin/managers/:id
  Response: Manager

PUT /api/admin/managers/:id
  Request:  Partial<Manager>
  Response: Manager

DELETE /api/admin/managers/:id
  Response: { success: boolean }

GET /api/admin/managers/:id/guest-houses
  Response: GuestHouse[] (assigned to manager)
```

#### Guest House Management
```
GET /api/admin/guest-houses
  Response: GuestHouse[]

POST /api/admin/guest-houses
  Request:  GuestHouse (without id)
  Response: GuestHouse (with generated id)

GET /api/admin/guest-houses/:id
  Response: GuestHouse with rooms

PUT /api/admin/guest-houses/:id
  Request:  Partial<GuestHouse>
  Response: GuestHouse

DELETE /api/admin/guest-houses/:id
  Response: { success: boolean }

GET /api/admin/guest-houses/:id/rooms
  Response: Room[]

GET /api/admin/guest-houses/:id/bookings
  Response: Booking[]
```

#### Room Management
```
GET /api/guest-houses/:ghId/rooms
  Response: Room[]

POST /api/guest-houses/:ghId/rooms
  Request:  Room (without id)
  Response: Room (with generated id)

GET /api/rooms/:id
  Response: Room

PUT /api/rooms/:id
  Request:  Partial<Room>
  Response: Room

DELETE /api/rooms/:id
  Response: { success: boolean }

PATCH /api/rooms/:id/sections/:sectionId
  Request:  Partial<RoomSection>
  Response: Room
```

#### Booking Management
```
GET /api/bookings
  Query: ?ghId=..., ?status=..., ?managerId=...
  Response: Booking[]

POST /api/bookings
  Request:  Booking (without ref)
  Response: Booking (with generated ref)

GET /api/bookings/:ref
  Response: Booking

PUT /api/bookings/:ref
  Request:  Partial<Booking>
  Response: Booking

DELETE /api/bookings/:ref
  Response: { success: boolean }

POST /api/bookings/:ref/approve
  Request:  { approvedBy: string }
  Response: Booking with status="confirmed"

POST /api/bookings/:ref/reject
  Request:  { reason: string, rejectedBy: string }
  Response: Booking with status="rejected"

POST /api/bookings/:ref/check-in
  Request:  { actualCheckinTime: string }
  Response: Booking with status="checked_in"

POST /api/bookings/:ref/check-out
  Request:  { actualCheckoutTime: string }
  Response: Booking with status="completed"
```

#### Maintenance Ticket Management
```
GET /api/guest-houses/:ghId/maintenance/tickets
  Response: MaintenanceTicket[]

POST /api/guest-houses/:ghId/maintenance/tickets
  Request:  MaintenanceTicket (without id)
  Response: MaintenanceTicket (with generated id)

GET /api/maintenance/tickets/:id
  Response: MaintenanceTicket

PUT /api/maintenance/tickets/:id
  Request:  Partial<MaintenanceTicket>
  Response: MaintenanceTicket

DELETE /api/maintenance/tickets/:id
  Response: { success: boolean }

POST /api/maintenance/tickets/:id/resolve
  Request:  { resolutionNote: string, resolvedAt: string }
  Response: MaintenanceTicket with status="resolved"
```

#### Reports & Analytics
```
GET /api/admin/reports/dashboard
  Response: {
    totalGuestHouses: number
    totalRooms: number
    totalManagers: number
    pendingApprovals: number
    monthlyBookings: number
    occupancyRate: number
  }

GET /api/reports/guest-house/:ghId/occupancy
  Query: ?startDate=..., ?endDate=...
  Response: {
    date: string
    occupancyPercentage: number
    roomsBooked: number
    roomsAvailable: number
  }[]

GET /api/reports/guest-house/:ghId/revenue
  Query: ?startDate=..., ?endDate=...
  Response: {
    date: string
    revenue: number
    bookings: number
  }[]

GET /api/reports/guest-house/:ghId/maintenance
  Query: ?status=..., ?startDate=...
  Response: MaintenanceTicket[]
```

### Error Response Standard
```javascript
{
  success: false,
  error: {
    code: "VALIDATION_ERROR" | "UNAUTHORIZED" | "FORBIDDEN" | "NOT_FOUND" | "CONFLICT" | "SERVER_ERROR",
    message: "Human-readable error message",
    details?: object  // Additional context
  }
}
```

### Authentication Header
```
All requests after login should include:
Authorization: Bearer {token}
```

---

## Development Setup

### System Requirements
- Node.js 16+ (or use Bun for faster installs)
- npm, yarn, or bun package manager
- VS Code (recommended)

### Installation
```bash
cd Frontend
npm install
# or
bun install
```

### Development Server
```bash
npm run dev
# Dev server runs on http://localhost:8080
# Hot Module Replacement (HMR) enabled
```

### Build for Production
```bash
npm run build           # Optimized production build
npm run build:dev       # Dev-mode build
npm run preview         # Preview production build locally
```

### Testing
```bash
npm run test            # Run all tests once
npm run test:watch      # Watch mode (re-run on file changes)

# E2E Testing with Playwright
npm install -D @playwright/test
npx playwright test
```

### Code Quality
```bash
npm run lint            # Check linting errors
# Fix automatically:
npm run lint -- --fix
```

### Project Configuration

**Port & Aliases:**
```typescript
// vite.config.ts
dev server: port 8080, host '::'
alias: @/ → src/
```

**Environment Setup:**
- Dark mode: Configured in tailwind.config.ts
- CSS Variables: Custom theme colors in globals (--primary, --sidebar-bg, etc.)
- Icons: Lucide React (344+ icons available)

### Important Scripts
```bash
npm run dev           # Start dev server
npm run build         # Production build
npm run preview       # Preview prod build
npm run lint          # Run ESLint
npm run test          # Run tests
npm run test:watch    # Watch tests
```

### File Watching & Auto-reload
- Vite automatically reloads on file changes
- Component changes reflect instantly in browser
- No manual refresh needed during development

---

## Key Integration Points for Backend

### React Query Setup (Already Installed)
The app already has `@tanstack/react-query` installed. To integrate APIs:

```typescript
// Example integration pattern:
import { useQuery, useMutation } from '@tanstack/react-query'

const { data: bookings } = useQuery({
  queryKey: ['bookings'],
  queryFn: () => fetch('/api/bookings').then(r => r.json())
})

const mutation = useMutation({
  mutationFn: (newBooking) => fetch('/api/bookings', {
    method: 'POST',
    body: JSON.stringify(newBooking)
  }),
  onSuccess: () => {
    // Invalidate and refetch
    queryClient.invalidateQueries({ queryKey: ['bookings'] })
  }
})
```

### Form Validation with Zod
Already configured. Example:

```typescript
import { z } from 'zod'

const bookingSchema = z.object({
  guests: z.array(z.object({ name: z.string(), email: z.string().email() })),
  checkin: z.string().refine(d => new Date(d) > new Date()),
  // ...validation rules
})

const form = useForm({ resolver: zodResolver(bookingSchema) })
```

---

## Notes for Backend Team

1. **API Documentation**: Create OpenAPI/Swagger docs for all endpoints
2. **Authentication**: JWT tokens recommended; implement refresh token flow
3. **Validation**: Mirror Zod schemas on backend for consistency
4. **CORS**: Enable CORS headers for cross-origin requests from frontend
5. **Rate Limiting**: Implement to prevent abuse
6. **Database**: Design normalized schema matching TypeScript interfaces
7. **Email Notifications**: SMTP config in Settings will be used for booking confirmations
8. **Timezone Handling**: Frontend sends ISO dates; backend should handle timezone conversions

---

## Architecture Decisions

### Why Context API instead of Redux?
- App data structure is relatively flat
- No deeply nested component trees requiring extensive prop-drilling
- Simpler setup and fewer dependencies

### Why shadcn/ui?
- Fully customizable with Tailwind CSS
- Excellent accessibility (Radix UI primitives)
- No lock-in; copy components into codebase

### Why Vite instead of Create React App?
- Faster dev server startup (~200ms vs 5-10s)
- Native ES modules
- Better build optimization
- Hot Module Replacement works great

### Why React Query?
- Industry standard for server-state management
- Built-in caching, refetching, and error handling
- Ready for perfect async data integration

---

**End of Context Document**  
*For questions or updates, refer to component source files or TypeScript interfaces.*
