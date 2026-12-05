
-- BARANGAY APPOINTMENT SYSTEM
-- Additional demonstration data
-- Uses existing Admin ID 3 and Resident ID 1

START TRANSACTION;

-- 1. ADD A DEMONSTRATION SERVICE
INSERT INTO services (name, description, is_active)
SELECT
    'Barangay Residency Certificate Demo',
    'Sample service for system demonstration',
    1
WHERE NOT EXISTS (
    SELECT 1 FROM services
    WHERE name = 'Barangay Residency Certificate Demo'
);

SET @service_id = (
    SELECT id FROM services
    WHERE name = 'Barangay Residency Certificate Demo'
    LIMIT 1
);

-- 2. ADD A DEMONSTRATION SCHEDULE
INSERT INTO schedules (
    official_id,
    schedule_date,
    start_time,
    end_time,
    max_appointments,
    is_available
)
SELECT 3, '2026-12-10', '09:00:00', '12:00:00', 10, 1
WHERE NOT EXISTS (
    SELECT 1 FROM schedules
    WHERE official_id = 3
      AND schedule_date = '2026-12-10'
      AND start_time = '09:00:00'
);

SET @schedule_id = (
    SELECT id FROM schedules
    WHERE official_id = 3
      AND schedule_date = '2026-12-10'
      AND start_time = '09:00:00'
    LIMIT 1
);

-- 3. ADD A DEMONSTRATION APPOINTMENT
INSERT INTO appointments (
    resident_id,
    service_id,
    schedule_id,
    status,
    remarks
)
SELECT 1, @service_id, @schedule_id,
       'pending', 'Sample demonstration appointment'
WHERE NOT EXISTS (
    SELECT 1 FROM appointments
    WHERE resident_id = 1
      AND service_id = @service_id
      AND schedule_id = @schedule_id
);

SET @appointment_id = (
    SELECT id FROM appointments
    WHERE resident_id = 1
      AND service_id = @service_id
      AND schedule_id = @schedule_id
    LIMIT 1
);

-- 4. ADD A RELATED NOTIFICATION
INSERT INTO notifications (
    user_id,
    appointment_id,
    message,
    is_read
)
SELECT 1, @appointment_id,
       'Your demonstration appointment is pending.',
       0
WHERE NOT EXISTS (
    SELECT 1 FROM notifications
    WHERE user_id = 1
      AND appointment_id = @appointment_id
      AND message = 'Your demonstration appointment is pending.'
);

COMMIT;
