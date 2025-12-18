from odoo import models, fields, api


class EmployeeInfo(models.Model):
    _name = "employee.info"
    _description = "Employee Information"
    _rec_name = "employee_id"

    employee_id = fields.Integer(string='Employee ID', required=True, unique=True)
    name = fields.Char(string='Name')
    image = fields.Binary(string='Image', attachment=True)
    active = fields.Boolean(default=True)

    # Computed field to show attendance records based on employee_id matching
    attendance_ids = fields.One2many(
        'employee.attendance',
        compute='_compute_attendance_ids',
        string='Attendance Records'
    )

    attendance_count = fields.Integer(string='Attendance Count', compute='_compute_attendance_count')

    @api.depends('employee_id')
    def _compute_attendance_ids(self):
        """Get attendance records by matching employee_id"""
        for record in self:
            record.attendance_ids = self.env['employee.attendance'].search([
                ('employee_id', '=', record.employee_id)
            ])

    @api.depends('employee_id')
    def _compute_attendance_count(self):
        """Count attendance records by matching employee_id"""
        for record in self:
            record.attendance_count = self.env['employee.attendance'].search_count([
                ('employee_id', '=', record.employee_id)
            ])

    def action_open_attendance(self):
        """Open attendance records filtered by employee_id"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Attendance Records',
            'res_model': 'employee.attendance',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.employee_id)],
            'context': {'default_employee_id': self.employee_id},
        }


class EmployeeAttendance(models.Model):
    _name = "employee.attendance"
    _description = "Employee Attendance"

    # Direct employee_id field - NO foreign key required
    employee_id = fields.Integer(string='Employee ID', required=True)
    
    # Computed field to show employee name (if exists in employee.info)
    employee_name = fields.Char(string='Employee Name', compute='_compute_employee_name', store=True)
    
    check_in = fields.Datetime(string='Check In')
    check_out = fields.Datetime(string='Check Out')

    status = fields.Boolean(
        string='Status',
        default=False,
        help="True = Inside, False = Outside"
    )

    check_in_ip_address = fields.Char(string='Check-in IP Address')
    check_out_ip_address = fields.Char(string='Check-out IP Address')

    @api.depends('employee_id')
    def _compute_employee_name(self):
        """Get employee name from employee.info if exists"""
        for record in self:
            employee_info = self.env['employee.info'].search([
                ('employee_id', '=', record.employee_id)
            ], limit=1)
            record.employee_name = employee_info.name if employee_info else False
