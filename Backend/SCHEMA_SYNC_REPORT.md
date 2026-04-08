# Schema-Model Synchronization Report

## Critical Issues Found

### 1. **Field Name Mismatches**

#### RoomResponse
- ❌ Schema uses: `gh_id`, `number`, `bhk_count`
- ✅ Model uses: `guest_house_id`, `room_number`, `bhk_count`

#### GuestHouseResponse
- ❌ Schema expects single `manager_id`
- ✅ Model has many-to-many via `GuestHouseManager`
- ⚠️ Need computed field or separate schema

#### RoomSectionResponse
- ❌ Schema uses: `section_id`
- ✅ Model uses: `section_key`

#### BookingResponse
- ❌ Schema uses: `checkin`, `checkout`
- ✅ Model uses: `checkin_at`, `checkout_at`
- ❌ Schema uses: `actual_checkin`, `actual_checkout`
- ✅ Model uses: `actual_checkin_at`, `actual_checkout_at`

#### SettingsResponse
- ❌ Schema uses: `checkin_time` and `checkout_time` as strings
- ✅ Model stores as `Time` objects (need conversion)
- ❌ Schema uses: `cleaning_buffer_mins`
- ✅ Model uses: `cleaning_buffer_minutes`

#### MaintenanceResponse
- ❌ Schema missing: `reported_at`, `block_bookings`, `work_started_at`
- ✅ Fields exist in model but not exposed

### 2. **Missing Schemas** (No Pydantic Schemas Defined)

- [ ] City
- [ ] Amenity
- [ ] RoomAmenity
- [ ] Guest (partial - only used in nested responses)
- [ ] PasswordReset
- [ ] GuestHouseManager
- [ ] TransportRequest
- [ ] Expense
- [ ] Notification
- [ ] AuditLog
- [ ] EmailLog

### 3. **Enum Value Mismatches**

#### Pattern Examples
- ❌ Schemas use lowercase: `"admin"`, `"manager"`
- ✅ Models use uppercase: `"ADMIN"`, `"MANAGER"`

#### Specific Cases
- Role patterns: `(admin|manager)` vs `(ADMIN|MANAGER)`
- Guest Type: `(employee|visitor)` vs `(EMPLOYEE|VISITOR)`
- Gender: `(male|female|other)` vs `(MALE|FEMALE|OTHER)`
- Booking Status occupancy: `(corporate|personal|other)` vs `(SINGLE_SECTION|ENTIRE_UNIT)`

### 4. **Missing Fields in Schemas**

#### BookingResponse
- Missing: `cancellation_reason`, `email_sent_at`

#### SettingsResponse
- Missing: `smtp_pass_encrypted` (intentionally omitted for security - good)
- Missing: `created_at`

#### RoomResponse
- Missing: `room_type`, `gender_type`, `capacity`, `bed_number`, `is_active`, `updated_at`

## Recommendations

1. ✅ Fix all field name mappings
2. ✅ Standardize enum values (use uppercase in schemas to match models)
3. ✅ Create missing schemas for orphaned models
4. ✅ Add `from_attributes=True` to all response schemas
5. ✅ Consider computed fields for object relationships
6. ⚠️ Review GuestHouseResponse structure for many-to-many managers

## Priority Order
1. **High**: Field name mismatches (RoomResponse, BookingResponse, SettingsResponse)
2. **High**: Enum value mismatches (will cause validation errors)
3. **Medium**: Missing schemas for utility models
4. **Medium**: Missing fields in existing schemas
5. **Low**: Documentation and consistency improvements
