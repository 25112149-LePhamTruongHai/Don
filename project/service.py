from typing import List, Dict
from models import ExamSchedule, Proctor

class AssignmentService:
    
    @staticmethod
    def is_conflict(target_proctor: Proctor, target_schedule: ExamSchedule, all_schedules: List[ExamSchedule]) -> bool:
        for schedule in all_schedules:
            if target_proctor in schedule.assigned_proctors:
                if schedule.date == target_schedule.date and schedule.slot == target_schedule.slot:
                    return True
        return False

    @staticmethod
    def auto_assign(schedules: List[ExamSchedule], proctors: List[Proctor]) -> List[str]:
        warnings = []
        workload = {p.id: 0 for p in proctors}

        for schedule in schedules:
            while not schedule.is_full:
                sorted_proctors = sorted(proctors, key=lambda p: workload[p.id])
                assigned_in_this_loop = False
                
                for proctor in sorted_proctors:
                    if not AssignmentService.is_conflict(proctor, schedule, schedules):
                        schedule.assign(proctor)
                        workload[proctor.id] += 1
                        assigned_in_this_loop = True
                        break
                
                if not assigned_in_this_loop:
                    warnings.append(f"Không đủ cán bộ trống lịch cho lớp {schedule.class_code} (Ngày {schedule.date}, Kíp {schedule.slot})")
                    break
                    
        return warnings

    @staticmethod
    def calculate_statistics(schedules: List[ExamSchedule], proctors: List[Proctor], rate: float = 150000.0) -> Dict[str, dict]:
        stats = {}
        for p in proctors:
            count = sum(1 for s in schedules if p in s.assigned_proctors)
            stats[p.id] = {
                "name": p.name,
                "total_slots": count,
                "total_money": count * rate
            }
        return stats