from odoo import models, fields  # type: ignore


class PrintCostConfig(models.Model):
    _name = 'print.cost.config'
    _description = 'Configuración costos impresión 3D'

    name = fields.Char(default="Configuración General")

    # COSTOS FIJOS
    internet_hour_cost = fields.Float("Costo internet / hora")
    electricity_hour_cost = fields.Float("Costo electricidad / hora")
    depreciation_hour_cost = fields.Float("Depreciación equipo / hora")
    capacity_increase_hour_cost = fields.Float("Aumento capacidad / hora")
    spare_parts_hour_cost = fields.Float("Repuestos / hora")
    postprocess_consumables_cost = fields.Float("Consumibles postprocesado")

    fiscal_charge_percent = fields.Float("Carga fiscal (%)")

    # MANO DE OBRA
    mo_concept_hour = fields.Float("MO Conceptualización / hora")
    mo_design_hour = fields.Float("MO Diseño / hora")
    mo_operation_hour = fields.Float("MO Operación / hora")
    mo_post_hour = fields.Float("MO Postprocesado / hora")