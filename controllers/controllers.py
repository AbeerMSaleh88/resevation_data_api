# -*- coding: utf-8 -*-
# from odoo import http


# class Reservations(http.Controller):
#     @http.route('/reservations/reservations', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/reservations/reservations/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('reservations.listing', {
#             'root': '/reservations/reservations',
#             'objects': http.request.env['reservations.reservations'].search([]),
#         })

#     @http.route('/reservations/reservations/objects/<model("reservations.reservations"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('reservations.object', {
#             'object': obj
#         })

