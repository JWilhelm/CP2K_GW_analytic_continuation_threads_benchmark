! Time of ZHEEVD for a 30x30 matrix (a) outside of OpenMP, (b) in an OpenMP region that is switched off by an IF clause,
! (c) in an OpenMP region with all threads.
! gfortran -O2 -fopenmp region_of_one_thread.F90 -lopenblas ; OMP_NUM_THREADS=8 OMP_PLACES=cores OMP_PROC_BIND=close ./a.out
program region_of_one_thread
   use omp_lib, only: omp_get_max_threads, omp_get_wtime
   implicit none
   integer, parameter :: dp = kind(0.0d0), n = 30, n_calls = 200
   integer :: i, j
   logical :: use_threads
   real(dp) :: x(n, n), t(4)
   complex(dp) :: a(n, n)

   use_threads = command_argument_count() > 0   ! .FALSE., but not known to the compiler
   call random_number(x)
   a = matmul(transpose(x), x)
   call diagonalize()                           ! starts the threads, not timed

   t(1) = omp_get_wtime()
   do i = 1, n_calls
      call diagonalize()
   end do
   t(2) = omp_get_wtime()
   do i = 1, n_calls
      !$omp parallel do if(use_threads)
      do j = 1, 1
         call diagonalize()
      end do
   end do
   t(3) = omp_get_wtime()
   do i = 1, n_calls
      !$omp parallel do
      do j = 1, 1
         call diagonalize()
      end do
   end do
   t(4) = omp_get_wtime()
   print '(a,i4)', 'OpenMP threads:                      ', omp_get_max_threads()
   print '(a,f8.3,a)', 'no OpenMP region:                    ', (t(2) - t(1))/n_calls*1000, ' ms per ZHEEVD'
   print '(a,f8.3,a)', 'OpenMP region with IF(.FALSE.):      ', (t(3) - t(2))/n_calls*1000, ' ms per ZHEEVD'
   print '(a,f8.3,a)', 'OpenMP region with all threads:      ', (t(4) - t(3))/n_calls*1000, ' ms per ZHEEVD'

contains

   subroutine diagonalize()
      integer, parameter :: lwork = 2*n + n*n + 64*n, lrwork = 1 + 5*n + 2*n*n, liwork = 3 + 5*n
      complex(dp) :: b(n, n), work(lwork)
      real(dp) :: eigenvalues(n), rwork(lrwork)
      integer :: iwork(liwork), info
      external :: zheevd
      b = a
      call zheevd('V', 'U', n, b, n, eigenvalues, work, lwork, rwork, lrwork, iwork, liwork, info)
      if (info /= 0) error stop 'ZHEEVD failed'
   end subroutine diagonalize

end program region_of_one_thread
