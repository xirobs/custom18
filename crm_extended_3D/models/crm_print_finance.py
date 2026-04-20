"""Campos financieros para el flujo de impresion 3D en CRM."""

from odoo import models, fields, api

class CrmLeadFinance(models.Model):
    """Agrega campos de costeo financiero al modelo `crm.lead`."""

    _inherit = 'crm.lead'  # type: ignore

    def _get_default_cost_value(self, field_name):
        """Obtiene valor por defecto desde la configuracion global de costos."""
        config = self.env['print.cost.config'].search([], limit=1)
        return getattr(config, field_name, 0.0) if config else 0.0

    # --------------------------------
    # SECCION 0: Datos maestro (tarifas base desde configuracion)
    # --------------------------------
    mo_concept_rate = fields.Float(
        string="Tarifa MO conceptualización",
        default=lambda self: self._get_default_cost_value('mo_concept_hour'),
    )
    mo_design_rate = fields.Float(
        string="Tarifa MO diseño",
        default=lambda self: self._get_default_cost_value('mo_design_hour'),
    )
    mo_operation_rate = fields.Float(
        string="Tarifa MO operación",
        default=lambda self: self._get_default_cost_value('mo_operation_hour'),
    )
    mo_post_rate = fields.Float(
        string="Tarifa MO postproceso",
        default=lambda self: self._get_default_cost_value('mo_post_hour'),
    )
    internet_hour_cost_master = fields.Float(
        string="Cuota internet / hora",
        default=lambda self: self._get_default_cost_value('internet_hour_cost'),
    )
    electricity_hour_cost_master = fields.Float(
        string="Consumo eléctrico / hora",
        default=lambda self: self._get_default_cost_value('electricity_hour_cost'),
    )
    depreciation_hour_cost_master = fields.Float(
        string="Depreciación / hora",
        default=lambda self: self._get_default_cost_value('depreciation_hour_cost'),
    )
    capacity_increase_hour_cost_master = fields.Float(
        string="Aumento capacidad / hora",
        default=lambda self: self._get_default_cost_value('capacity_increase_hour_cost'),
    )
    spare_parts_hour_cost_master = fields.Float(
        string="Repuestos / hora",
        default=lambda self: self._get_default_cost_value('spare_parts_hour_cost'),
    )
    postprocess_consumables_cost_master = fields.Float(
        string="Consumibles postproceso",
        default=lambda self: self._get_default_cost_value('postprocess_consumables_cost'),
    )
    fiscal_charge_percent_master = fields.Float(
        string="Carga fiscal (%)",
        default=lambda self: self._get_default_cost_value('fiscal_charge_percent'),
    )

    # --------------------------------
    # SECCION 1: Datos de impresion
    # --------------------------------
    filament_id = fields.Many2one(
        'product.product',
        string="Filamento"
    )

    filament_grams = fields.Float("Gramos usados")

    print_hours = fields.Integer("Horas impresión")
    print_time_minutes = fields.Integer("Minutos impresión")
    print_time_seconds = fields.Integer("Segundos impresión")

    dead_time_hours = fields.Integer("Tiempo muerto")
    dead_time_minutes = fields.Integer("Minutos tiempo muerto")
    dead_time_seconds = fields.Integer("Segundos tiempo muerto")

    units = fields.Integer(
        string="Cantidad piezas",
        default=1
    )

    # --------------------------------
    # SECCION 2: Mano de obra
    # --------------------------------
    mo_concept_hours = fields.Float("Horas conceptualización")
    mo_design_hours = fields.Float("Horas diseño")
    mo_operation_hours = fields.Float("Horas operación")
    mo_postprocess_hours = fields.Float("Horas postprocesado")

    accessory_ids = fields.One2many(
        'crm.print.accessory.line',
        'lead_id'
    )

    # --------------------------------
    # SECCION 3: Resultados financieros
    # --------------------------------
    unit_cost = fields.Float(
        compute="_compute_costs",
        store=True
    )

    total_cost = fields.Float(
        compute="_compute_costs",
        store=True
    )

    price_50 = fields.Float(compute="_compute_costs")
    price_75 = fields.Float(compute="_compute_costs")
    price_100 = fields.Float(compute="_compute_costs")
    distributor_margin_percent = fields.Float(
        string="% margen distribuidor",
        default=35.0,
        help="Margen aplicado para propuesta de precio a distribuidor.",
    )
    price_distributor = fields.Float(
        string="Precio distribuidor",
        compute="_compute_price_tiers",
        store=True,
    )
    price_1_12 = fields.Float(
        string="Precio unitario 1-12 piezas",
        compute="_compute_price_tiers",
        store=True,
        digits=(16, 0),
    )
    price_12_24 = fields.Float(
        string="Precio unitario 12-24 piezas",
        compute="_compute_price_tiers",
        store=True,
        digits=(16, 0),
    )
    price_24_plus = fields.Float(
        string="Precio unitario 24+ piezas",
        compute="_compute_price_tiers",
        store=True,
        digits=(16, 0),
    )
    selected_unit_price = fields.Float(
        string="Precio unitario según cantidad",
        compute="_compute_price_tiers",
        store=True,
        digits=(16, 0),
    )
    selected_total_price = fields.Float(
        string="Precio total según cantidad",
        compute="_compute_price_tiers",
        store=True,
        digits=(16, 0),
    )

    accessories_total = fields.Float(
        string="Total accesorios",
        compute="_compute_cost_breakdown",
        store=True,
    )
    cost_material = fields.Float(string="Monto material", compute="_compute_cost_breakdown", store=True)
    cost_energy = fields.Float(string="Monto energía", compute="_compute_cost_breakdown", store=True)
    cost_internet = fields.Float(string="Monto internet", compute="_compute_cost_breakdown", store=True)
    cost_depreciation = fields.Float(string="Monto depreciación", compute="_compute_cost_breakdown", store=True)
    mo_cost = fields.Float(string="Monto mano de obra", compute="_compute_cost_breakdown", store=True)
    pct_material = fields.Float(string="% material", compute="_compute_cost_breakdown", store=True)
    pct_energy = fields.Float(string="% energía", compute="_compute_cost_breakdown", store=True)
    pct_internet = fields.Float(string="% internet", compute="_compute_cost_breakdown", store=True)
    pct_depreciation = fields.Float(string="% depreciación", compute="_compute_cost_breakdown", store=True)
    pct_labor = fields.Float(string="% mano de obra", compute="_compute_cost_breakdown", store=True)
    pct_accessories = fields.Float(string="% accesorios", compute="_compute_cost_breakdown", store=True)
    cost_fiscal = fields.Float(string="Monto fiscal", compute="_compute_cost_breakdown", store=True)
    pct_fiscal = fields.Float(string="% fiscal", compute="_compute_cost_breakdown", store=True)

    @api.depends(
        'filament_grams',
        'print_hours',
        'print_time_minutes',
        'print_time_seconds',
        'dead_time_hours',
        'dead_time_minutes',
        'dead_time_seconds',
        'units',
        'mo_concept_rate',
        'mo_design_rate',
        'mo_operation_rate',
        'mo_post_rate',
        'internet_hour_cost_master',
        'electricity_hour_cost_master',
        'depreciation_hour_cost_master',
        'capacity_increase_hour_cost_master',
        'spare_parts_hour_cost_master',
        'postprocess_consumables_cost_master',
        'fiscal_charge_percent_master',
        'mo_concept_hours',
        'mo_design_hours',
        'mo_operation_hours',
        'mo_postprocess_hours',
        'accessory_ids',
        'accessory_ids.subtotal'
    )
    def _compute_costs(self):
        """Calcula costo total, costo unitario y precios sugeridos."""

        for lead in self:
            print_hours = (lead.print_hours or 0.0) + (lead.print_time_minutes or 0.0) / 60.0 + (lead.print_time_seconds or 0.0) / 3600.0
            dead_time = (lead.dead_time_hours or 0.0) + (lead.dead_time_minutes or 0.0) / 60.0 + (lead.dead_time_seconds or 0.0) / 3600.0
            machine_hours = print_hours + dead_time

            filament_unit_price = 0.0
            if lead.filament_id:
                filament_unit_price = lead.filament_id.standard_price or lead.filament_id.lst_price or 0.0
            filament_cost = lead.filament_grams * (filament_unit_price / 1000.0)

            electricity_cost = machine_hours * (lead.electricity_hour_cost_master or 0.0)
            internet_cost = machine_hours * (lead.internet_hour_cost_master or 0.0)
            depreciation_cost = machine_hours * (lead.depreciation_hour_cost_master or 0.0)
            capacity_cost = machine_hours * (lead.capacity_increase_hour_cost_master or 0.0)
            spare_parts_cost = machine_hours * (lead.spare_parts_hour_cost_master or 0.0)
            postprocess_consumables = lead.postprocess_consumables_cost_master or 0.0

            mo_cost = (
                lead.mo_concept_hours * (lead.mo_concept_rate or 0.0) +
                lead.mo_design_hours * (lead.mo_design_rate or 0.0) +
                lead.mo_operation_hours * (lead.mo_operation_rate or 0.0) +
                lead.mo_postprocess_hours * (lead.mo_post_rate or 0.0)
            )

            accessories_cost = sum(
                line.subtotal if line.subtotal else (
                    (line.quantity or 0.0) * (
                        line.price_unit or
                        (line.product_id and (line.product_id.standard_price or line.product_id.lst_price)) or
                        0.0
                    )
                )
                for line in lead.accessory_ids
            )

            subtotal = (
                filament_cost +
                electricity_cost +
                internet_cost +
                depreciation_cost +
                capacity_cost +
                spare_parts_cost +
                postprocess_consumables +
                mo_cost +
                accessories_cost
            )
            fiscal_amount = subtotal * (lead.fiscal_charge_percent_master or 0.0) / 100.0
            total = subtotal + fiscal_amount

            lead.total_cost = total
            lead.unit_cost = total / (lead.units or 1)

            lead.price_50 = lead.unit_cost * 1.5
            lead.price_75 = lead.unit_cost * 1.75
            lead.price_100 = lead.unit_cost * 2

    @api.depends('unit_cost', 'price_50', 'price_75', 'price_100', 'distributor_margin_percent', 'units')
    def _compute_price_tiers(self):
        """Calcula propuestas de precio por tramo de volumen y distribuidor."""
        for lead in self:
            # Redondeo comercial: sin decimales y a la decena mas cercana.
            price_1_12 = lead.price_100 or (lead.unit_cost * 2)
            price_12_24 = lead.price_75 or (lead.unit_cost * 1.75)
            price_24_plus = lead.price_50 or (lead.unit_cost * 1.5)
            price_distributor = lead.unit_cost * (1 + (lead.distributor_margin_percent or 0.0) / 100.0)

            lead.price_1_12 = int(round(price_1_12 / 10.0) * 10)
            lead.price_12_24 = int(round(price_12_24 / 10.0) * 10)
            lead.price_24_plus = int(round(price_24_plus / 10.0) * 10)
            lead.price_distributor = int(round(price_distributor / 10.0) * 10)
            qty = lead.units or 0
            if qty <= 12:
                lead.selected_unit_price = lead.price_1_12
            elif qty <= 24:
                lead.selected_unit_price = lead.price_12_24
            else:
                lead.selected_unit_price = lead.price_24_plus
            lead.selected_total_price = int(round((lead.selected_unit_price * qty), 0))

    @api.depends('total_cost', 'filament_grams', 'filament_id', 'print_hours', 'print_time_minutes', 'print_time_seconds', 'dead_time_hours', 'dead_time_minutes', 'dead_time_seconds', 'mo_concept_hours', 'mo_design_hours', 'mo_operation_hours', 'mo_postprocess_hours', 'mo_concept_rate', 'mo_design_rate', 'mo_operation_rate', 'mo_post_rate', 'internet_hour_cost_master', 'electricity_hour_cost_master', 'depreciation_hour_cost_master', 'fiscal_charge_percent_master', 'accessory_ids.subtotal')
    def _compute_cost_breakdown(self):
        """Calcula montos y porcentajes para separar pagos por rubro de costo."""
        for lead in self:
            print_hours = (lead.print_hours or 0.0) + (lead.print_time_minutes or 0.0) / 60.0 + (lead.print_time_seconds or 0.0) / 3600.0
            dead_time = (lead.dead_time_hours or 0.0) + (lead.dead_time_minutes or 0.0) / 60.0 + (lead.dead_time_seconds or 0.0) / 3600.0
            machine_hours = print_hours + dead_time
            filament_unit_price = 0.0
            if lead.filament_id:
                filament_unit_price = lead.filament_id.standard_price or lead.filament_id.lst_price or 0.0
            material = (lead.filament_grams * filament_unit_price / 1000.0) if lead.filament_id else 0.0
            energy = machine_hours * (lead.electricity_hour_cost_master or 0.0)
            internet = machine_hours * (lead.internet_hour_cost_master or 0.0)
            depreciation = machine_hours * (lead.depreciation_hour_cost_master or 0.0)
            fiscal_percent = lead.fiscal_charge_percent_master or 0.0
            fiscal = ((lead.total_cost or 0.0) * fiscal_percent) / (100.0 + fiscal_percent) if lead.total_cost else 0.0
            labor = (
                lead.mo_concept_hours * (lead.mo_concept_rate or 0.0) +
                lead.mo_design_hours * (lead.mo_design_rate or 0.0) +
                lead.mo_operation_hours * (lead.mo_operation_rate or 0.0) +
                lead.mo_postprocess_hours * (lead.mo_post_rate or 0.0)
            )
            accessories = sum(
                line.subtotal if line.subtotal else (
                    (line.quantity or 0.0) * (
                        line.price_unit or
                        (line.product_id and (line.product_id.standard_price or line.product_id.lst_price)) or
                        0.0
                    )
                )
                for line in lead.accessory_ids
            )
            total = lead.total_cost or 0.0

            lead.accessories_total = accessories
            lead.cost_material = material
            lead.cost_energy = energy
            lead.cost_internet = internet
            lead.cost_depreciation = depreciation
            lead.mo_cost = labor
            lead.pct_material = (material / total * 100.0) if total else 0.0
            lead.pct_energy = (energy / total * 100.0) if total else 0.0
            lead.pct_internet = (internet / total * 100.0) if total else 0.0
            lead.pct_depreciation = (depreciation / total * 100.0) if total else 0.0
            lead.pct_labor = (labor / total * 100.0) if total else 0.0
            lead.pct_accessories = (accessories / total * 100.0) if total else 0.0
            lead.cost_fiscal = fiscal
            lead.pct_fiscal = (fiscal / total * 100.0) if total else 0.0
        