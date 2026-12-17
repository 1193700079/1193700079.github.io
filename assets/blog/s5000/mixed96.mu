// C++17 host arithmetic test by default. Define USE_MUSA to include GPU kernels.
// Inputs are synthetic FP32 arrays [N,96]. No models, files or external runtime
// are required in the host build. The three variants compute X^T A + V^T G.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

#ifdef USE_MUSA
#include <musa_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif

constexpr int H = 96;
constexpr int P = H * H;
struct Inputs { const float *x, *a, *v, *g; };

HD inline float step(Inputs f, int row, int col, int i, float z) {
    z = fmaf(f.x[i*H+row], f.a[i*H+col], z);
    return fmaf(f.v[i*H+row], f.g[i*H+col], z);
}

HD inline float tree(float a, float b, float c, float d) {
    return (a+b)+(c+d);
}

// The lane ownership changes. Ordered inputs to each accumulator do not.
HD inline float private_four(Inputs f, int r, int c, int n) {
    float q[4] = {};
    for (int i=0; i<n; ++i) {
        int s=i%4;
        q[s]=step(f,r,c,i,q[s]);
    }
    return tree(q[0],q[1],q[2],q[3]);
}

HD inline float serial(Inputs f, int r, int c, int n) {
    float z=0;
    for (int i=0; i<n; ++i) z=step(f,r,c,i,z);
    return z;
}

float host_stripes(Inputs f, int r, int c, int n) {
    float part[4]={};
    for (int s=0; s<4; ++s)
        for (int i=s; i<n; i+=4) part[s]=step(f,r,c,i,part[s]);
    return tree(part[0],part[1],part[2],part[3]);
}

#ifdef USE_MUSA
#define CHECK(call) do { auto err=(call); if (err!=musaSuccess) { \
    std::fprintf(stderr,"%s: %s\n",#call,musaGetErrorString(err)); std::exit(2); } } while (0)

__global__ void stripes(Inputs f, int n, float *out) {
    __shared__ float part[4*H];
    int t=threadIdx.x, r=blockIdx.x, c=t%H;
    float z=0;
    for(int i=t/H;i<n;i+=4) z=step(f,r,c,i,z);
    part[t]=z;
    __syncthreads();
    if(t<H) out[r*H+c]=tree(part[t],part[t+H],part[t+2*H],part[t+3*H]);
}

template<bool Four>
__global__ void local_accum(Inputs f, int n, float *out) {
    int r=blockIdx.x, c=threadIdx.x;
    if(c>=H) return;
    out[r*H+c]=Four?private_four(f,r,c,n):serial(f,r,c,n);
}

static void launch(int which, Inputs f, int n, float *out) {
    if (which==0) stripes<<<H,4*H>>>(f,n,out);
    else if (which==1) local_accum<true><<<H,128>>>(f,n,out);
    else local_accum<false><<<H,128>>>(f,n,out);
}

static void device_run(const std::vector<float>& input, int n, std::vector<float> (&out)[3]) {
    float *data=nullptr, *grad=nullptr;
    CHECK(musaMalloc((void**)&data,input.size()*sizeof(float)));
    CHECK(musaMalloc((void**)&grad,P*sizeof(float)));
    CHECK(musaMemcpy(data,input.data(),input.size()*sizeof(float),musaMemcpyHostToDevice));
    Inputs f{data,data+n*H,data+2*n*H,data+3*n*H};
    musaEvent_t start,stop;
    CHECK(musaEventCreate(&start));
    CHECK(musaEventCreate(&stop));
    for(int k=0;k<3;++k) {
        CHECK(musaMemset(grad,0xff,P*sizeof(float)));
        launch(k,f,n,grad);
        CHECK(musaGetLastError());
        CHECK(musaMemcpy(out[k].data(),grad,P*sizeof(float),musaMemcpyDeviceToHost));
        for(int j=0;j<40;++j) launch(k,f,n,grad);
    }
    CHECK(musaDeviceSynchronize());
    // Microbench only. Same stream, 6 forward/rotated runs per schedule.
    for(int rep=0;rep<6;++rep) for(int j=0;j<3;++j) {
        int k=(rep/2+(rep%2?2-j:j))%3;
        CHECK(musaEventRecord(start,0));
        for(int it=0;it<256;++it) launch(k,f,n,grad);
        CHECK(musaEventRecord(stop,0));
        CHECK(musaEventSynchronize(stop));
        CHECK(musaGetLastError());
        float ms=0;
        CHECK(musaEventElapsedTime(&ms,start,stop));
        std::printf("kernel_us,%d,%d,%d,%.6f\n",n,k,rep,1000.0*ms/256);
    }
    CHECK(musaEventDestroy(start)); CHECK(musaEventDestroy(stop));
    CHECK(musaFree(grad)); CHECK(musaFree(data));
}
#endif

int main() {
#ifdef USE_MUSA
    std::puts("backend=musa schedules=0:stripes,1:private_four,2:serial");
#else
    std::puts("backend=host arithmetic check only");
#endif
    int total=0, changed[2]={};
    for(int n: {1,2,3,4,5,6,7,8,12,36,64,72,108,144}) {
        std::vector<float> input(4*n*H);
        std::uint32_t state=2026u+std::uint32_t(n);
        for(float &x:input) {
            state=1664525u*state+1013904223u;
            x=(int(state>>8)-8388608)*0x1p-23f;
        }
        std::vector<float> result[3];
        for(auto& a:result) a.resize(P);
        Inputs f{input.data(),input.data()+n*H,input.data()+2*n*H,input.data()+3*n*H};
#ifdef USE_MUSA
        device_run(input,n,result);
#else
        for(int r=0;r<H;++r) for(int c=0;c<H;++c) {
            int k=r*H+c;
            result[0][k]=host_stripes(f,r,c,n);
            result[1][k]=private_four(f,r,c,n);
            result[2][k]=serial(f,r,c,n);
        }
#endif
        int diff[2]={};
        double worst[3]={};
        for(int k=0;k<P;++k) {
            double ref=0;
            for(int i=0;i<n;++i) {
                int a=i*H+k/H,b=i*H+k%H;
                ref+=double(f.x[a])*f.a[b]+double(f.v[a])*f.g[b];
            }
            for(int j=0;j<3;++j) {
                float v=result[j][k];
                if(!std::isfinite(v)) return 3;
                worst[j]=std::max(worst[j],std::abs(double(v)-ref));
                if(j && std::memcmp(&v,&result[0][k],sizeof(v))) ++diff[j-1];
            }
        }
        std::printf("n=%d outputs=%d four_diff=%d serial_diff=%d max_abs_vs_fp64=%.8g,%.8g,%.8g\n",
                    n,P,diff[0],diff[1],worst[0],worst[1],worst[2]);
        changed[0]+=diff[0];changed[1]+=diff[1];total+=P;
    }
    std::printf("outputs=%d four_diff=%d serial_diff=%d\n",total,changed[0],changed[1]);
    return (changed[0]!=0 || changed[1]==0) ? 1 : 0;
}
