import math
x=(1.0,0.5,0.25); y=1.0; noise_var=1.0
mu_plus=x[0]+x[1]+x[2]
mu_minus=-x[0]+x[1]+x[2]
w_plus=math.exp(-((y-mu_plus)**2)/(2*noise_var))
w_minus=math.exp(-((y-mu_minus)**2)/(2*noise_var))
p=w_plus/(w_plus+w_minus)
print(f'P(+1|y)={p:.8f}, P(-1|y)={1-p:.8f}, LLR={math.log(p/(1-p)):.8f}')
