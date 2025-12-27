import { useHumanInTheLoop } from '@copilotkit/react-core';
import type { Parameter } from '@copilotkit/shared';

export function PurchaseApproval() {
  const parameters = [
    {
      name: 'items',
      type: 'object[]',
      description: 'Items to purchase',
      attributes: [
        { name: 'material_id', type: 'string' },
        { name: 'name', type: 'string' },
        { name: 'quantity', type: 'number' },
        { name: 'unit_cost', type: 'number' },
        { name: 'total_cost', type: 'number' }
      ]
    },
    {
      name: 'total_amount',
      type: 'number',
      description: 'Total purchase amount CAD'
    },
    {
      name: 'vendor',
      type: 'string',
      description: "Vendor name (Home Depot, Lowe's, etc.)"
    }
  ] as const satisfies Parameter[];

  useHumanInTheLoop<typeof parameters>({
    name: 'approve_material_purchase',
    description: 'Request user approval for material purchases over $100 CAD',
    parameters,
    render: (props) => {
      if (props.status !== 'executing') return <></>;

      const items = props.args.items ?? [];
      const total = props.args.total_amount ?? 0;
      const vendor = props.args.vendor ?? 'Vendor';

      const postDecision = async (approved: boolean) => {
        try {
          await fetch('/api/v1/sourcing/purchase', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              items: items.map((it) => ({
                material_id: it.material_id,
                name: it.name,
                quantity: it.quantity,
                unit_cost_cad: it.unit_cost
              })),
              total_amount: total,
              vendor,
              approved,
              approved_at: new Date().toISOString()
            })
          });
        } catch {
          // Best-effort: still allow the agent to continue.
        }
      };

      return (
        <div className="border-2 border-yellow-300 bg-yellow-50 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-gray-900">Purchase Approval Required</h3>
            <span className="text-sm text-gray-700">{vendor}</span>
          </div>

          <p className="text-sm text-gray-700">
            Total: <span className="font-bold">${total.toFixed(2)} CAD</span>
          </p>

          {items.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-600">
                    <th className="py-1 pr-2">Item</th>
                    <th className="py-1 pr-2">Qty</th>
                    <th className="py-1 pr-2">Unit</th>
                    <th className="py-1">Total</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((it, i) => (
                    <tr key={i} className="border-t border-yellow-200">
                      <td className="py-2 pr-2 text-gray-900">{it.name}</td>
                      <td className="py-2 pr-2 text-gray-700">{it.quantity}</td>
                      <td className="py-2 pr-2 text-gray-700">${it.unit_cost.toFixed(2)}</td>
                      <td className="py-2 text-gray-900 font-semibold">${it.total_cost.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : null}

          <div className="flex gap-3">
            <button
              className="flex-1 px-4 py-2 rounded-lg border border-yellow-300 bg-white text-gray-900 font-semibold hover:bg-yellow-100"
              onClick={async () => {
                await postDecision(false);
                props.respond({ approved: false });
              }}
            >
              Reject
            </button>
            <button
              className="flex-1 px-4 py-2 rounded-lg bg-yellow-400 text-gray-900 font-semibold hover:bg-yellow-300"
              onClick={async () => {
                await postDecision(true);
                props.respond({ approved: true });
              }}
            >
              Approve
            </button>
          </div>
        </div>
      );
    }
  });

  return null;
}
