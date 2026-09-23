

def scalar_trace(values, period=3, tau=.25):
    period = integer(period, 1)
    online = {'value': np.array([0.])}
    hard, soft = copy_network(online), copy_network(online)
    rows = []
    for count, value in enumerate(values, 1):
        if not math.isfinite(value):
            raise ValueError('Finite scalar required')
        # Values stand for online parameters AFTER this gradient update.
        online['value'][0] = value
        hard_before = float(hard['value'][0])
        soft_before = float(soft['value'][0])
        if count % period == 0:
            update_target(hard, online)
        update_target(soft, online, tau)
        rows.append(dict(update=count, online=value, hard_used=hard_before,
                         soft_used=soft_before, hard_next=float(hard['value'][0]),
                         soft_next=float(soft['value'][0])))
    return rows


def demo():
    online = network(4)
    target = copy_network(online)
    x = encode([0, 1, 2, 3])
    a, r, d = [1, 1, 1, 1], [0., 0., 0., 1.], [False, False, False, True]
    nx = encode([1, 2, 3, 0])
    fixed = targets(target, r, nx, d)
    before = forward(online, x)[0]
    loss, g = loss_gradient(online, x, a, fixed)
    for k in online:
        online[k] -= .05 * g[k]
    still_fixed = targets(target, r, nx, d)
    update_target(target, online)
    copied = targets(target, r, nx, d)
    return dict(scalar_trace=scalar_trace([1., 2., 3., 4., 5., 6.]),
                gamma=.9, tau_new_weight=.25, equivalent_rho_old_weight=.75,
                predictions_before=before.tolist(), predictions_after=forward(online, x)[0].tolist(),
                targets_before=fixed.tolist(), targets_after_online_step=still_fixed.tolist(),
                targets_after_copy=copied.tolist(), half_squared_loss_before=loss,
                half_squared_loss_after=loss_gradient(online, x, a, fixed)[0],
                terminal_target=float(copied[-1]))
