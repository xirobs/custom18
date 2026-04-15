"""Motor de costeo 3D para oportunidades CRM."""

from odoo import models, fields, api


class CrmLead3DCostEngine(models.Model):
    """Extiende `crm.lead` con variables y resultados de costeo 3D."""

    _inherit = 'crm.lead'  # type: ignore

    # -----------------------------------------------------------------
    # SECCION 1: Variables de produccion (insumos, tiempos y cantidades)
    # -----------------------------------------------------------------

    filament_type_id = fields.Many2one('product.product',string="Filamento")

    material_grams = fields.Float( string="Gramos de material")

    print_hours = fields.Float("Tiempo impresión (horas)")

    print_time_dead = fields.Float(string="Tiempo muerto (hrs)")

    units = fields.Integer(string="Cantidad de piezas",default=1)

    material_cost_kg = fields.Float(compute="_compute_costs",store=True)

    filament_id = fields.Many2one('product.product',string="Material / Filamento")

    mo_concept_hours = fields.Float("Horas conceptualización")
    mo_design_hours = fields.Float("Horas diseño")
    mo_operation_hours = fields.Float("Horas operación")
    mo_postprocess_hours = fields.Float("Horas postprocesado")
    mo_cost = fields.Float("Costo mano de obra",compute="_compute_costs",store=True)

    extra_accessories = fields.One2many( 'crm.print.accessory.line','lead_id', string="Accesorios")

    cost_material = fields.Float(string="Costo material",compute="_compute_cost_material",store=True)
    cost_energy = fields.Float(string="Costo energía",compute="_compute_costs",store=True)
    cost_internet = fields.Float(string="Costo internet",compute="_compute_costs",store=True)
    cost_depreciation = fields.Float(string="Costo depreciación",compute="_compute_costs",store=True)

    print_progress = fields.Float(string="Progreso impresión %",compute="_compute_print_progress",store=True)
    # -------------------------------------
    # SECCION 2: Resultados calculados 3D
    # -------------------------------------

    unit_cost = fields.Float(
        "Costo unitario",
        compute="_compute_costs",
        store=True
    )

    total_cost = fields.Float(
        "Costo total",
        compute="_compute_costs",
        store=True
    )

    price_50 = fields.Float("Precio venta 50%", compute="_compute_costs", store=True)
    price_75 = fields.Float("Precio venta 75%", compute="_compute_costs", store=True)
    price_100 = fields.Float("Precio venta 100%", compute="_compute_costs", store=True)

    # ---------------------------------------
    # SECCION 3: Motor de calculo de costos
    # ---------------------------------------
    @api.depends('print_hours', 'mo_postprocess_hours')
    def _compute_print_progress(self):
        """Calcula progreso relativo del postproceso sobre horas de impresion."""
        for rec in self:
            if rec.print_hours:
                rec.print_progress = (rec.mo_postprocess_hours / rec.print_hours) * 100
            else:
                rec.print_progress = 0
    
    @api.depends(
        'filament_type_id',
        'material_grams',
        'print_hours',
        'print_time_dead',
        'units',
        'mo_concept_hours',
        'mo_design_hours',
        'mo_operation_hours',
        'mo_postprocess_hours',
        'extra_accessories.subtotal'
    )
    def _compute_costs(self):
        """Calcula costos directos y precios de simulacion por oportunidad."""

        config = self.env['print.cost.config'].search([], limit=1)

        for lead in self:
            
            filament_cost = 0
            cost_energy = 0
            cost_internet = 0
            cost_depreciation = 0
            mo_cost = 0
            accessories_cost = 0
            
            if config:
                filament_cost = lead.material_grams * (
                    (lead.filament_type_id.standard_price or 0) / 1000
                )

                cost_energy = lead.print_hours * config.electricity_hour_cost
                cost_internet = lead.print_hours * config.internet_hour_cost
                cost_depreciation = lead.print_hours * config.depreciation_hour_cost

                mo_cost = (
                    lead.mo_concept_hours * config.mo_concept_hour +
                    lead.mo_design_hours * config.mo_design_hour +
                    lead.mo_operation_hours * config.mo_operation_hour +
                    lead.mo_postprocess_hours * config.mo_post_hour
                )

            accessories_cost = sum(
                lead.extra_accessories.mapped('subtotal')
            )

            total_cost = (
                filament_cost +
                cost_energy +
                cost_internet +
                cost_depreciation +
                mo_cost +
                accessories_cost
            )
            
            lead.cost_material = filament_cost
            lead.cost_energy = cost_energy
            lead.cost_internet = cost_internet
            lead.cost_depreciation = cost_depreciation
            lead.mo_cost = mo_cost

            lead.total_cost = total_cost
            lead.unit_cost = total_cost / (lead.units or 1)

            lead.price_50 = lead.unit_cost * 1.5
            lead.price_75 = lead.unit_cost * 1.75
            lead.price_100 = lead.unit_cost * 2

    @api.depends('material_grams', 'filament_id')
    def _compute_cost_material(self):
        """Calcula costo de material segun gramos usados y costo del filamento."""
        for rec in self:
            if rec.filament_id and rec.material_grams:
                rec.cost_material = (rec.material_grams * rec.filament_id.standard_price ) / 1000
            else:
                rec.cost_material = 0

    def action_simulate_3d_cost(self):
        """Ejecuta simulacion asegurando que exista una configuracion base."""
        config = self.env['print.cost.config'].search([], limit=1)
        if not config:
            config = self.env['print.cost.config'].create({
                'name': 'Configuración general',
                'electricity_hour_cost': 0,
                'internet_hour_cost': 0,
                'depreciation_hour_cost': 0,
                'mo_concept_hour': 0,
                'mo_design_hour': 0,
                'mo_operation_hour': 0,
                'mo_post_hour': 0,
            })
        
        for rec in self:
            total = 0

            # costo material
            if rec.material_grams and rec.filament_id:
                total += (rec.material_grams * rec.filament_id.standard_price) / 1000
            else:
                total = 0

            # costo energía
            total += rec.print_hours * config.electricity_hour_cost

            # costo internet
            total += rec.print_hours * config.internet_hour_cost

            # costo depreciación
            total += rec.print_hours * config.depreciation_hour_cost

            rec.total_cost = total

            if rec.price_100:
                rec.margin = ((rec.price_100 - rec.total_cost) / rec.price_100) * 100
