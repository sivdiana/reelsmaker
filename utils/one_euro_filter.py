import math

class OneEuroFilter:
    """
    One Euro Filter с корректной зависимостью от dt.
    См. https://cristal.univ-lille.fr/~casiez/1euro/
    """

    def __init__(self, freq, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.freq = freq            # ожидаемая частота (для t=0 можно использовать 1/freq)
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_prev = None
        self.dx_prev = 0.0
        self.t_prev = None

    @staticmethod
    def _alpha(cutoff, dt):
        # alpha(fc, dt) = 1 / (1 + 1/(2π fc dt))
        if cutoff <= 0:
            return 1.0
        return 1.0 / (1.0 + (1.0 / (2.0 * math.pi * cutoff * dt)))

    def filter(self, x, t):
        # Инициализация
        if self.x_prev is None:
            self.x_prev = x
            self.t_prev = t
            return x

        dt = t - self.t_prev
        # если вдруг одинаковый timestamp — пропускаем адаптацию
        if dt <= 0:
            return self.x_prev

        # 1) фильтр производной
        dx = (x - self.x_prev) / dt
        alpha_d = self._alpha(self.d_cutoff, dt)
        dx_hat = alpha_d * dx + (1 - alpha_d) * self.dx_prev

        # 2) адаптивный cutoff
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)

        # 3) основной фильтр
        alpha = self._alpha(cutoff, dt)
        x_hat = alpha * x + (1 - alpha) * self.x_prev

        # обновление состояния
        self.x_prev = x_hat
        self.dx_prev = dx_hat
        self.t_prev = t
        return x_hat
