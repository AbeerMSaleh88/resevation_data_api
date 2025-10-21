from datetime import timedelta
import json
import logging
from odoo import http, _ , SUPERUSER_ID
from odoo.http import request,Controller
from .login import validate_api_key
from odoo import models,fields
from .common import invalid_response, valid_response
_logger=logging.getLogger(__name__)

class PatientInfo(Controller):
    @validate_api_key
    @http.route('/api/patient/read-file-no' , methods=["GET","POST"], type="http",auth="none",csrf=False, cors='*')
    def read_patient_info(self,**args):
        file_no = args.get('file_no')
        print(file_no)

        if not file_no:
            return invalid_response("missing_field", "file_no number is required", 400)

        patient_obj = request.env['res.partner'].with_user(SUPERUSER_ID)
        partner_obj=patient_obj.search([('file_no', '=', file_no)], limit=1)
        if not partner_obj:
            return invalid_response("error", "customer with this file number doesnt exist", 400)
        data = {
            "id": partner_obj.id,
            "name": partner_obj.name,
            "phone": partner_obj.phone,
            "file_no": partner_obj.file_no,
            "nationality_id":partner_obj.nationality_id.name,
            "emirates_id": partner_obj.emirates_id,
            "banks":[{                "acc_number":act.acc_number,
                "bank_id": act.bank_id.name,
                "allow_out_payment": act.allow_out_payment} for act in partner_obj.bank_ids ]
        }
        # banks=[]
        # bank_ids=partner_obj.bank_ids
        # for act in bank_ids:
        #     banks.append({
        #         "acc_number":act.acc_number,
        #         "bank_id": act.bank_id.name,
        #         "allow_out_payment": act.allow_out_payment,
        #     })
        # data["banks"]=banks

        return valid_response(data, status=200)

    @validate_api_key
    @http.route('/api/reservation/read-by-status',methods=["GET"],type="http",auth="public",cors='*')
    def read_paient_id(self,**args):
        patient_id= args.get('partner_id')
        state=args.get('state')
        if not all([patient_id, state]):
            return invalid_response("missing_field","patient id and state   is required",400)
        partner_obj=request.env['reservations'].with_user(SUPERUSER_ID)
        partner_obj=partner_obj.search([('partner_id','=',patient_id),('state','=',state)])
        if not partner_obj:
            return invalid_response("error","either the patient or the corresponding state doesnt exist",400)
        try:
            data = []

            for r in partner_obj:
                reservation_dict = {
                    'reservation_name': r.name,
                    'reservation_date': r.reservation_date,
                    'confirmation_man': r.confirmation_man.name if r.confirmation_man else None,
                    'sales_team': r.sales_team.name if r.sales_team else None,
                    'consultations': [{
                        'consultation_name': c.consultation_id.name,
                        'consultation_doctor': c.doctor_id.name if c.doctor_id else None,
                        'reservation_time': c.reservation_time if c.reservation_time else None,
                        'coordinator_man': c.coordinator_man.name if c.coordinator_man else None
                    } for c in r.consultation_ids],
                    'treatments':[{
                        'traetment name':t.treatment_id.name,
                        'doctor name':t.doctor_id.name,
                        'price': t.price,
                        'quantity': t.quantity,
                        'due': t.due,

                    }for t in r.treatment_ids]
                }

                # for c in r.consultation_ids:
                #     reservation_dict['consultations'].append({
                #         'consultation_name': c.consultation_id.name,
                #         'consultation_doctor': c.doctor_id.name if c.doctor_id else None,
                #         'reservation_time': c.reservation_time if c.reservation_time else None,
                #         'coordinator_man': c.coordinator_man.name if c.coordinator_man else None
                #     })
                # for t in r.treatment_ids:
                #     reservation_dict['treatments'].append({
                #         'traetment name':t.treatment_id.name,
                #         'doctor name':t.doctor_id.name,
                #         'price': t.price,
                #         'quantity': t.quantity,
                #         'due': t.due,
                #
                #     })
                data.append(reservation_dict)
        except Exception as error:
            return invalid_response("error",str(error),400)
        return valid_response(data, status=200)



    # @http.route('/api/reservation/create', methods=["POST"], type="http", auth="public", csrf=False, cors='*')
    # def create_reservation(self, **kwargs):
    #     try:
    #         # Parse JSON payload
    #         try:
    #             payload = json.loads(request.httprequest.data.decode())
    #         except ValueError:
    #             return request.make_response(
    #                 json.dumps({"error": "Invalid JSON"}),
    #                 headers=[('Content-Type', 'application/json')],
    #                 status=400
    #             )
    #
    #         # Required fields
    #         partner_id = payload.get('partner_id')
    #         reservation_date = payload.get('reservation_date')
    #         consultations = payload.get('consultations')  # list of dicts with consultation_id and doctor_id
    #         print('----  ')
    #         if not partner_id or not reservation_date or not consultations:
    #             return request.make_response(
    #                 json.dumps({"error": "Missing required fields"}),
    #                 headers=[('Content-Type', 'application/json')],
    #                 status=400
    #             )
    #
    #         # Prepare one2many commands for consultations
    #         consultation_commands = []
    #         for c in consultations:
    #             consultation_id = c.get('consultation_id')
    #             doctor_id = c.get('doctor_id')
    #
    #             if not consultation_id or not doctor_id:
    #                 continue  # skip invalid entries
    #
    #             consultation_commands.append((0, 0, {
    #                 'consultation_id': consultation_id,
    #                 'doctor_id': doctor_id,
    #                 'reservation_time': reservation_date,
    #             }))
    #         print('----  consultation_commands ',consultation_commands)
    #         # Create reservation with consultations
    #         reservation = request.env['reservations'].sudo().create({
    #             'partner_id': partner_id,
    #             'reservation_date': reservation_date,
    #             'consultation_ids': consultation_commands,
    #         })
    #         print('-------- reservation ',reservation)
    #
    #         # Prepare response consultations info
    #         consultations_data = []
    #         for cons in reservation.consultation_ids:
    #             consultations_data.append({
    #                 'consultation_name': cons.consultation_id.name if cons.consultation_id else None,
    #                 'doctor_name': cons.doctor_id.name if cons.doctor_id else None,
    #             })
    #
    #         # Return response
    #         response_data = {
    #             "reservation": {
    #                 "id": reservation.id,
    #                 "partner_id": reservation.partner_id.id,
    #                 "reservation_date": str(reservation.reservation_date),
    #             },
    #             "consultations": consultations_data
    #         }
    #
    #         return request.make_response(
    #             json.dumps(response_data),
    #             headers=[('Content-Type', 'application/json')],
    #             status=201
    #         )
    #
    #     except Exception as e:
    #         return request.make_response(
    #             json.dumps({"error": str(e)}),
    #             headers=[('Content-Type', 'application/json')],
    #             status=500
    #         )

    # @http.route('/api/reservation/create', methods=["POST"], type="http", auth="public", csrf=False, cors='*')
    # def create_reservation(self, **kwargs):
    #     payload = json.loads(request.httprequest.data.decode())
    #     partner_id = payload.get('partner_id')
    #     reservation_date = payload.get('reservation_date')
    #     consultations = payload.get('consultations')  # list of dicts with consultation_id and doctor_id
    #
    #     if not all([partner_id, reservation_date, consultations]):
    #         return invalid_response("missing fields",
    #                                 "error because one of this is missing partner_id,reservation_date, consultations",
    #                                 400)
    #     # Prepare one2many commands for consultations
    #     consultation_command = []
    #     for c in consultations:
    #         consultation_id = c.get('consultation_id')
    #         doctor_id = c.get('doctor_id')
    #         if not all([consultation_id, doctor_id]):
    #             return invalid_response("missing fields", "consultation_id ,doctor_id both are required", 400)
    #
    #         consultation_command.append((0, 0, {'consultation_id': consultation_id,
    #                                             'doctor_id': doctor_id,
    #                                             'reservation_time': reservation_date}))
    #
    #     print(',,,,,,,,,,,,,,,,,consultation_command', consultation_command)
    #     resrvation = request.env['reservations'].with_user(SUPERUSER_ID)
    #     reservation = resrvation.create({
    #         'partner_id': partner_id,
    #         'reservation_date': reservation_date,
    #         'consultation_ids': consultation_command
    #
    #     }
    #
    #     )
    #     consultation_data = []
    #     for cons in reservation.consultation_ids:
    #         consultation_data.append({
    #             'consultation_name': cons.consultation_id.name if cons.consultation_id else None,
    #             'doctor_name': cons.doctor_id.name if cons.doctor_id.name else None
    #         })
    #
    #     response_data = {
    #         "reservation": {
    #             'partner_id': partner_id,
    #             'reservation_date': reservation_date},
    #         "consultations": consultation_data
    #     }
    #
    #     return valid_response(response_data, 200)
    #
    @validate_api_key
    @http.route('/api/reservation/create',methods=["POST"],type="http",auth="public",csrf=False,cors='*')
    def create_res(self,**kwargs):
        payload=json.loads(request.httprequest.data.decode())
        partner_id= payload.get('patient')
        reservation_date=payload.get('reservation_date')
        consultations=payload.get('consultations')
        if not all([partner_id,reservation_date,consultations]):
            return invalid_response("missing field","partner_id,reservation_date,consultations are required to create reservations",400)
        consultation_command=[]
        for c in consultations:
            consultation_id=c.get('consultation_id')
            doctor_id=c.get('doctor_id')
            if not all([consultation_id,doctor_id]):
                return invalid_response("missing field","consultation_id,doctor_id are necessary to craete reservation",400)

            consultation_command.append((0,0,{'consultation_id':consultation_id,
                                              'doctor_id':doctor_id,
                                              'reservation_time':reservation_date}))

        reservation=request.env['reservations'].with_user(SUPERUSER_ID)
        reservation=reservation.create({
            'partner_id':partner_id,
            'reservation_date':reservation_date,
            'consultation_ids':consultation_command
        })
        consultaion_data=[]
        for c in reservation.consultation_ids:
            consultaion_data.append({
                'doctor_name' :c.doctor_id.name if c.doctor_id.name else None,
            'consultation_id' : c.consultation_id.name if c.consultation_id.name else None
            })

        response_data={
            'reservations':{
                'partner_id':partner_id,
                'reservation_date':reservation_date
            },
            'consultations':consultaion_data
        }
        return valid_response(response_data,200)
    @http.route('/api/create/contact',type="http",methods=["POST"],auth="public",csrf=False,cors="*")
    def create_contact(self,**kwargs):
        payload=json.loads(request.httprequest.data.decode())
        first_name = payload.get('first_name')
        last_name = payload.get('last_name')
        phone = payload.get('phone')
        nationality_id = payload.get('nationality_id')
        lang = payload.get('lang')
        country_id = payload.get('country_id')
        sex = payload.get('sex')
        phone_1 = payload.get('phone_1')
        emirates_id = payload.get('emirates_id')
        date_of_birth = payload.get('date_of_birth')
        team_id = payload.get('team_id')
        if not all ([first_name,last_name,phone,nationality_id,lang,country_id,sex,phone_1,emirates_id,date_of_birth,team_id]):
            return invalid_response('missing fields',"dont forget any of the field",400)

        try:
            contact=request.env['res.partner'].with_user(SUPERUSER_ID)
            contact=contact.create({
                'name': f"{first_name} {last_name}",
                'first_name':first_name,
                'last_name':last_name,
                'phone':phone,
                'nationality_id': nationality_id,
                'lang': lang,
                'country_id': country_id,
                'sex': sex,
                'phone_1': phone_1,
                'emirates_id': emirates_id,
                'date_of_birth': date_of_birth,
                'team_id': team_id
            })
        except Exceptions as error:
            return invalid_response("error",str(error),400)

        response_data={
            'id':contact.id,
            'first_name': first_name,
            'last_name': last_name,
            'phone': phone,
            'nationality_id': nationality_id,
            'lang': lang,
            'country_id': country_id,
            'sex': sex,
            'phone_1': phone_1,
            'emirates_id': emirates_id,
            'date_of_birth': date_of_birth,
            'team_id': team_id

        }
        return valid_response(response_data,200)
    #asdfghjg

    @http.route('/api/reservation/status/update', type='http', auth='public', methods=['POST'], csrf=False, cors='*')
    def update_reservation_to_arrived(self, **kwargs):
            # Read and parse JSON payload
            payload = json.loads(request.httprequest.data.decode())
            reservation_id = payload.get('reservation_id')
            nationality_id = payload.get('nationality_id')
            country_id = payload.get('country_id')
            lang = payload.get('lang')

            if not reservation_id:
                return invalid_response("Missing field", "Reservation ID is required", 400)

            reservation = (request.env['reservations'].with_user(SUPERUSER_ID))
            reservation = reservation.browse(reservation_id)
            if not reservation.exists():
                return invalid_response("Not Found", f"Reservation {reservation_id} not found", 404)

            # Update related partner (contact/patient)
            partner = reservation.partner_id
            if not partner:
                return invalid_response("Missing partner", "Reservation has no linked partner", 400)

            update_vals = {}
            if nationality_id:
                update_vals['nationality_id'] = nationality_id
            if country_id:
                update_vals['country_id'] = country_id
            if lang:
                update_vals['lang'] = lang

            if update_vals:
                partner.with_user(SUPERUSER_ID).write(update_vals)


            if hasattr(reservation, 'reservation_arrived'):
                reservation.with_user(SUPERUSER_ID).reservation_arrived()
            else:
                return invalid_response("Error", "Button action_arrived not found", 400)

            return valid_response({
                "reservation_id": reservation.id,
                "new_state":reservation.state,
                "partner_updated": True
            }, 200)













